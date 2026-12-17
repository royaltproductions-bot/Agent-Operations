"""Daily probe of allowlisted Hugging Face Spaces (HF media step 3).

Runs only in its own GitHub Actions workflow. For each allowlisted Space it
records the public API signature (to confirm the adapter's api_name and
parameters), makes one call with a fixed non-buyer prompt through
tools.gambit_hf_media, saves any sample for inspection, and appends a
pass/fail row. It never touches Gambit's worker state and always exits 0.
"""
from __future__ import annotations

import concurrent.futures
from datetime import datetime, timezone
import json
import os
import sys
import time

from tools import gambit_hf_media as hf

STATE_PATH = "ops/gambit/hf_probe.json"
MAX_ROWS = 120
VIEW_TIMEOUT = 90
EXTENSIONS = {"image": "png", "video": "mp4", "audio": "wav"}


def _now():
    return datetime.now(timezone.utc)


def load(path):
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
        if isinstance(data, dict):
            data.setdefault("runs", [])
            data.setdefault("media_state", {})
            data.setdefault("api", {})
            return data
    except (OSError, ValueError):
        pass
    return {"runs": [], "media_state": {}, "api": {}}


def _view_api(space):
    client = hf._anonymous_client(space)
    return client.view_api(print_info=False, return_format="dict")


def api_summary(spec):
    """Endpoint names and parameter names only; never prompts or outputs."""
    pool = concurrent.futures.ThreadPoolExecutor(max_workers=1)
    try:
        info = pool.submit(_view_api, spec["space"]).result(timeout=VIEW_TIMEOUT)
    except Exception as exc:
        return {"ok": False, "reason": type(exc).__name__}
    finally:
        pool.shutdown(wait=False, cancel_futures=True)
    endpoints = (info or {}).get("named_endpoints") or {}
    summary = {"ok": True, "endpoints": sorted(endpoints)[:20]}
    target = endpoints.get(spec["api_name"])
    summary["api_name_found"] = target is not None
    if target:
        summary["parameters"] = [str(p.get("parameter_name") or p.get("label"))
                                 for p in target.get("parameters") or []][:20]
        expected = set(spec["args"]("x"))
        summary["parameters_match"] = expected <= set(summary["parameters"])
    return summary


def probe(data, out_dir, now=None):
    now = now or _now()
    os.makedirs(out_dir, exist_ok=True)
    prompt_ids = sorted(hf.PROMPTS)
    prompt_id = prompt_ids[now.toordinal() % len(prompt_ids)]
    for key, spec in hf.SPACES.items():
        api = api_summary(spec)
        data["api"][key] = dict(api, checked_at=now.isoformat())
        started = time.monotonic()
        result = hf.generate(data["media_state"], key, prompt_id, now=now)
        seconds = round(time.monotonic() - started, 1)
        record = data["media_state"].get("hf_media", {}).get("spaces", {}).get(key, {})
        row = {"at": now.isoformat(), "day": now.date().isoformat(), "key": key,
               "prompt_id": prompt_id, "ok": bool(result.get("ok")),
               "reason": result.get("reason"), "seconds": seconds,
               "license": record.get("license"),
               "api_name_found": api.get("api_name_found")}
        if result.get("ok") and result.get("data"):
            name = f"{key}-{now.strftime('%Y%m%dT%H%M')}.{EXTENSIONS.get(result.get('kind'), 'bin')}"
            with open(os.path.join(out_dir, name), "wb") as handle:
                handle.write(result["data"])
            row["sample"] = name
            row["bytes"] = len(result["data"])
        data["runs"].append(row)
    data["runs"] = data["runs"][-MAX_ROWS:]
    data["summary"] = summarize(data["runs"])
    return data


def summarize(runs):
    """Distinct days with at least one success, over the last 5 probe days."""
    days = sorted({row["day"] for row in runs})[-5:]
    ok_days = sorted({row["day"] for row in runs if row["ok"] and row["day"] in days})
    return {"probe_days": len(days), "success_days": len(ok_days),
            "stop_rule_met": len(days) >= 5 and len(ok_days) < 3}


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    path = argv[0] if argv else STATE_PATH
    out_dir = argv[1] if len(argv) > 1 else "hf-samples"
    data = load(path)
    try:
        probe(data, out_dir)
    except Exception as exc:  # A probe must never fail the job before saving.
        data.setdefault("errors", []).append(
            {"at": _now().isoformat(), "reason": type(exc).__name__})
        data["errors"] = data["errors"][-20:]
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, sort_keys=True)
        handle.write("\n")
    print(json.dumps({"hf_probe": data.get("summary"),
                      "last": data["runs"][-len(hf.SPACES):]}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
