"""Core logic: find new SEC Form D filings and turn them into funding leads.

No Apify dependency here, so it can be tested locally.
"""
from __future__ import annotations

import datetime as dt
import json
import time
import urllib.parse
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

SEARCH_URL = "https://efts.sec.gov/LATEST/search-index"
ARCHIVE_URL = "https://www.sec.gov/Archives/edgar/data/{cik}/{adsh_nodash}/primary_doc.xml"
FILING_INDEX_URL = "https://www.sec.gov/Archives/edgar/data/{cik}/{adsh_nodash}/"
COMPANY_URL = "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={cik}&type=D"

SECURITY_NAMES = {
    "isEquityType": "Equity", "isDebtType": "Debt", "isOptionToAcquireType": "Option/Warrant",
    "isSecurityToBeAcquiredType": "Security to be acquired (e.g. SAFE)", "isPooledInvestmentFundType": "Pooled fund interest",
    "isTenantInCommonType": "Tenant-in-common", "isMineralPropertyType": "Mineral property", "isOtherType": "Other",
}

FUND_GROUPS = {"Pooled Investment Fund", "Hedge Fund", "Private Equity Fund", "Venture Capital Fund", "Other Investment Fund"}


class SecClient:
    def __init__(self, user_agent: str, min_interval: float = 0.15):
        self.user_agent = user_agent
        self.min_interval = min_interval  # SEC fair-access limit is 10 req/s
        self._last = 0.0

    def get(self, url: str) -> bytes:
        wait = self.min_interval - (time.monotonic() - self._last)
        if wait > 0:
            time.sleep(wait)
        last_err = None
        for attempt in range(4):
            self._last = time.monotonic()
            req = urllib.request.Request(url, headers={"User-Agent": self.user_agent, "Accept-Encoding": "identity"})
            try:
                with urllib.request.urlopen(req, timeout=30) as r:
                    return r.read()
            except urllib.error.HTTPError as e:
                if e.code in (401, 403, 404):
                    raise RuntimeError(f"SEC returned {e.code} for {url}") from e
                last_err = e
            except Exception as e:  # retry timeouts and connection errors
                last_err = e
                time.sleep(1.5 * (attempt + 1))
        raise RuntimeError(f"SEC request failed after retries: {url}: {last_err}")


def search_filings(client: SecClient, start: dt.date, end: dt.date, query: str = "", max_hits: int = 2000):
    """Yield Form D search hits (newest first), paging 100 at a time."""
    seen = 0
    frm = 0
    while seen < max_hits:
        params = {"forms": "D", "dateRange": "custom", "startdt": start.isoformat(), "enddt": end.isoformat(), "from": str(frm)}
        if query:
            params["q"] = query
        data = json.loads(client.get(SEARCH_URL + "?" + urllib.parse.urlencode(params)))
        hits = data.get("hits", {}).get("hits", [])
        if not hits:
            return
        for h in hits:
            yield h
            seen += 1
            if seen >= max_hits:
                return
        frm += len(hits)
        if frm >= data["hits"]["total"]["value"] or frm >= 10000:
            return


def _t(node, path, default=None):
    if node is None:
        return default
    el = node.find(path)
    if el is None or el.text is None:
        return default
    return el.text.strip()


def _num(s):
    if s is None:
        return None
    try:
        return float(s)
    except ValueError:
        return None  # e.g. "Indefinite"


def parse_form_d(xml_bytes: bytes) -> dict:
    root = ET.fromstring(xml_bytes)
    iss = root.find("primaryIssuer")
    off = root.find("offeringData")
    addr = iss.find("issuerAddress") if iss is not None else None
    yoi = iss.find("yearOfInc") if iss is not None else None

    people = []
    for p in root.findall("relatedPersonsList/relatedPersonInfo"):
        name = " ".join(x for x in [_t(p, "relatedPersonName/firstName"), _t(p, "relatedPersonName/lastName")] if x)
        roles = [r.text.strip() for r in p.findall("relatedPersonRelationshipList/relationship") if r.text]
        if name:
            people.append({"name": name, "roles": roles})

    amounts = off.find("offeringSalesAmounts") if off is not None else None
    total_offering_raw = _t(amounts, "totalOfferingAmount")
    investors = off.find("investors") if off is not None else None
    securities = []
    tos = off.find("typesOfSecuritiesOffered") if off is not None else None
    if tos is not None:
        for child in tos:
            if child.tag.startswith("is") and (child.text or "").strip().lower() == "true":
                securities.append(SECURITY_NAMES.get(child.tag, child.tag[2:].replace("Type", "")))
        other = _t(tos, "descriptionOfOtherType")
        if other:
            securities.append(other)

    first_sale = _t(off, "typeOfFiling/dateOfFirstSale/value")
    return {
        "companyName": _t(iss, "entityName"),
        "cik": (_t(iss, "cik") or "").lstrip("0"),
        "entityType": _t(iss, "entityType"),
        "jurisdictionOfIncorporation": _t(iss, "jurisdictionOfInc"),
        "yearOfIncorporation": _t(yoi, "value"),
        "incorporatedWithinFiveYears": (_t(yoi, "withinFiveYears") or "").lower() == "true",
        "street": " ".join(x for x in [_t(addr, "street1"), _t(addr, "street2")] if x) or None,
        "city": _t(addr, "city"),
        "state": _t(addr, "stateOrCountry"),
        "zip": _t(addr, "zipCode"),
        "companyPhone": _t(iss, "issuerPhoneNumber"),
        "industryGroup": _t(off, "industryGroup/industryGroupType"),
        "revenueRange": _t(off, "issuerSize/revenueRange") or _t(off, "issuerSize/aggregateNetAssetValueRange"),
        "isAmendment": (_t(off, "typeOfFiling/newOrAmendment/isAmendment") or "").lower() == "true",
        "dateOfFirstSale": first_sale,
        "securitiesOffered": securities,
        "totalOfferingAmountUsd": _num(total_offering_raw),
        "totalOfferingIndefinite": (total_offering_raw or "").lower() == "indefinite",
        "totalAmountSoldUsd": _num(_t(amounts, "totalAmountSold")),
        "totalRemainingUsd": _num(_t(amounts, "totalRemaining")),
        "minimumInvestmentUsd": _num(_t(off, "minimumInvestmentAccepted")),
        "numberOfInvestors": int(_t(investors, "totalNumberAlreadyInvested") or 0) if investors is not None else None,
        "exemptions": [i.text.strip() for i in off.findall("federalExemptionsExclusions/item") if i.text] if off is not None else [],
        "executives": people,
    }


def lead_score(rec: dict) -> tuple[int, list[str]]:
    """0-100 heuristic: how useful is this as a fresh B2B sales lead."""
    score, why = 30, []
    sold = rec.get("totalAmountSoldUsd") or 0
    if sold >= 10_000_000:
        score += 30; why.append("raised $10M+")
    elif sold >= 2_000_000:
        score += 22; why.append("raised $2M+")
    elif sold >= 500_000:
        score += 12; why.append("raised $500K+")
    if rec.get("incorporatedWithinFiveYears"):
        score += 12; why.append("young company (<5 yrs)")
    if not rec.get("isAmendment"):
        score += 10; why.append("new filing, not an amendment")
    fs = rec.get("dateOfFirstSale")
    if fs:
        try:
            age = (dt.date.today() - dt.date.fromisoformat(fs)).days
            if age <= 60:
                score += 10; why.append("first sale within 60 days")
        except ValueError:
            pass
    if rec.get("industryGroup") in FUND_GROUPS:
        score -= 35; why.append("investment fund, not an operating company")
    if rec.get("companyPhone"):
        score += 3
    return max(0, min(100, score)), why


def build_lead(client: SecClient, hit: dict) -> dict | None:
    src = hit["_source"]
    adsh = src["adsh"]
    cik = src["ciks"][0].lstrip("0")
    nodash = adsh.replace("-", "")
    rec = parse_form_d(client.get(ARCHIVE_URL.format(cik=cik, adsh_nodash=nodash)))
    rec.update({
        "filedDate": src.get("file_date"),
        "formType": src.get("form"),
        "accessionNumber": adsh,
        "filingUrl": FILING_INDEX_URL.format(cik=cik, adsh_nodash=nodash),
        "edgarCompanyUrl": COMPANY_URL.format(cik=cik),
    })
    rec["leadScore"], rec["leadReasons"] = lead_score(rec)
    return rec


def passes(rec: dict, opts: dict) -> bool:
    if opts.get("excludeFunds", True) and rec.get("industryGroup") in FUND_GROUPS:
        return False
    if opts.get("excludeAmendments", True) and rec.get("isAmendment"):
        return False
    if opts.get("onlyYoungCompanies") and not rec.get("incorporatedWithinFiveYears"):
        return False
    if (rec.get("totalAmountSoldUsd") or 0) < float(opts.get("minAmountRaisedUsd") or 0):
        return False
    groups = [g.lower() for g in opts.get("industryGroups") or []]
    if groups and (rec.get("industryGroup") or "").lower() not in groups:
        return False
    states = [s.upper() for s in opts.get("states") or []]
    if states and (rec.get("state") or "").upper() not in states:
        return False
    if (rec.get("leadScore") or 0) < int(opts.get("minLeadScore") or 0):
        return False
    return True
