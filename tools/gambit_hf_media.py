"""Bounded, anonymous calls to an allowlisted set of free Hugging Face Spaces.

Owner rules (12-17): $0, anonymous access only (no account, token or card),
GitHub Actions only, fixed allowlist with commercial-use licenses, never send
buyer data or briefs to a public Space (only Gambit's own fixed prompts), no
face-swap, voice cloning or real people, and a Space failure must never block
polling or bidding. Every public function here returns a result instead of
raising, and callers must treat a failure as "media unavailable".
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import os
import urllib.request

COMMERCIAL_LICENSES = frozenset({"apache-2.0", "mit"})
TIMEOUT_SECONDS = 150
LICENSE_TIMEOUT = 20
CONNECT_TIMEOUT = 60
DAILY_LIMIT_PER_SPACE = 8
DAILY_LIMIT_TOTAL = 16
BREAKER_FAILURES = 3
BREAKER_HOURS = 24
MAX_OUTPUT_BYTES = 12_000_000

# Fixed, non-buyer prompts. No people, brands or likenesses.
PROMPTS = {
    "product_still": ("Studio product photograph of a plain ceramic coffee mug on a "
                      "wooden desk, soft window light, shallow depth of field, no text"),
    "abstract_banner": ("Wide abstract banner of flowing teal and amber gradients with "
                        "subtle geometric lines, clean modern style, no text"),
    "workspace_scene": ("Tidy minimalist home office with a laptop, a notebook and a "
                        "potted plant, morning light, no people, no text"),
}

SPACES = {
    "flux_schnell": {
        "space": "black-forest-labs/FLUX.1-schnell",
        "model": "black-forest-labs/FLUX.1-schnell",
        "kind": "image",
        "api_name": "/infer",
        "args": lambda prompt: dict(prompt=prompt, seed=0, randomize_seed=True,
                                    width=1024, height=768, num_inference_steps=4),
    },
}


def _now():
    return datetime.now(timezone.utc)


def _ledger(state, now):
    media = state.setdefault("hf_media", {})
    day = now.date().isoformat()
    if media.get("day") != day:
        media["day"] = day
        media["usage"] = {}
    media.setdefault("usage", {})
    media.setdefault("spaces", {})
    return media


def _fetch_license(model):
    request = urllib.request.Request(
        "https://huggingface.co/api/models/" + model,
        headers={"User-Agent": "gambit-media-probe"})
    with urllib.request.urlopen(request, timeout=LICENSE_TIMEOUT) as response:
        info = json.load(response)
    license_name = (info.get("cardData") or {}).get("license")
    if not license_name:
        for tag in info.get("tags") or []:
            if str(tag).startswith("license:"):
                license_name = str(tag).split(":", 1)[1]
                break
    return str(license_name or "").lower()


def _anonymous_client(space):
    from gradio_client import Client
    # Anonymous only: never forward a Hugging Face token even if one is set.
    for name in ("HF_TOKEN", "HUGGING_FACE_HUB_TOKEN", "HUGGINGFACE_TOKEN"):
        os.environ.pop(name, None)
    return Client(space, verbose=False, analytics_enabled=False,
                  httpx_kwargs={"timeout": CONNECT_TIMEOUT})


def _predict(spec, prompt):
    client = _anonymous_client(spec["space"])
    job = client.submit(api_name=spec["api_name"], **spec["args"](prompt))
    return job.result(timeout=TIMEOUT_SECONDS)


def _output_bytes(result, kind):
    path = result[0] if isinstance(result, (list, tuple)) and result else result
    if isinstance(path, dict):
        path = path.get("path") or path.get("video") or path.get("name")
    if not isinstance(path, str) or not os.path.isfile(path):
        raise ValueError("output_missing")
    size = os.path.getsize(path)
    if not 5_000 < size <= MAX_OUTPUT_BYTES:
        raise ValueError("output_size_invalid")
    with open(path, "rb") as handle:
        data = handle.read()
    if kind == "image":
        from PIL import Image
        import io
        with Image.open(io.BytesIO(data)) as image:
            image.verify()
    return data


def available(state, key, now=None):
    now = now or _now()
    if key not in SPACES:
        return False, "not_allowlisted"
    if os.getenv("GITHUB_ACTIONS") != "true":
        return False, "actions_only"
    media = _ledger(state, now)
    record = media["spaces"].get(key) or {}
    if record.get("open_until") and record["open_until"] > now.isoformat():
        return False, "circuit_open"
    if media["usage"].get(key, 0) >= DAILY_LIMIT_PER_SPACE:
        return False, "daily_limit_space"
    if sum(media["usage"].values()) >= DAILY_LIMIT_TOTAL:
        return False, "daily_limit_total"
    return True, "ok"


def generate(state, key, prompt_id, now=None):
    """Return {"ok", "reason", "data", "kind"}; never raises."""
    now = now or _now()
    try:
        if prompt_id not in PROMPTS:
            return {"ok": False, "reason": "prompt_not_fixed", "data": None}
        ok, reason = available(state, key, now)
        if not ok:
            return {"ok": False, "reason": reason, "data": None}
        spec = SPACES[key]
        media = _ledger(state, now)
        record = media["spaces"].setdefault(key, {})
        if record.get("license_checked") != media["day"]:
            try:
                record["license"] = _fetch_license(spec["model"])
                record["license_checked"] = media["day"]
            except Exception as exc:
                return _failed(record, now, "license_unverified_" + type(exc).__name__)
        if record.get("license") not in COMMERCIAL_LICENSES:
            return {"ok": False, "reason": "license_not_commercial", "data": None}
        media["usage"][key] = media["usage"].get(key, 0) + 1
        try:
            data = _output_bytes(_predict(spec, PROMPTS[prompt_id]), spec["kind"])
        except Exception as exc:
            return _failed(record, now, type(exc).__name__)
        record["failures"] = 0
        record.pop("open_until", None)
        record["last_ok"] = now.isoformat()
        record["successes"] = record.get("successes", 0) + 1
        return {"ok": True, "reason": "ok", "data": data, "kind": spec["kind"]}
    except Exception as exc:  # A media tool must never break the worker.
        return {"ok": False, "reason": "adapter_error_" + type(exc).__name__, "data": None}


def _failed(record, now, reason):
    record["failures"] = record.get("failures", 0) + 1
    record["last_error"] = reason[:80]
    record["last_error_at"] = now.isoformat()
    if record["failures"] >= BREAKER_FAILURES:
        record["open_until"] = (now + timedelta(hours=BREAKER_HOURS)).isoformat()
    return {"ok": False, "reason": reason[:80], "data": None}
