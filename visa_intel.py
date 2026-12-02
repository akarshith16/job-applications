"""Company Visa Sponsorship Intelligence: Official IND/UK Registries, Live News Analysis & JD Verification."""

from __future__ import annotations

import csv
import html
import io
import json
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent
SPONSORS_CACHE_PATH = REPO_ROOT / "data" / "sponsors_cache.json"
USER_AGENT = "Mozilla/5.0 (compatible; Startup-Role-Radar-VisaIntel/1.0)"

NL_IND_URL = "https://ind.nl/en/public-register-recognised-sponsors/public-register-regular-labour-and-highly-skilled-migrants"
UK_GOV_PAGE_URL = "https://www.gov.uk/government/publications/register-of-licensed-sponsors-workers"

_LEGAL_SUFFIX_RE = re.compile(
    r"\b(b\.?v\.?|n\.?v\.?|gmbh|ag|s\.?l\.?|s\.?a\.?|s\.?a\.?s\.?|ltd\.?|limited|inc\.?|corp\.?|"
    r"llc|plc|co\.?|holding|holdings|group|international|netherlands|europe|uk|deutschland|spain|ireland|technologies|technology)\b",
    re.I,
)

_JD_NO_SPONSOR_RE = re.compile(
    r"\b(no\s+visa\s+sponsorship|without\s+(?:visa\s+)?sponsorship|unable\s+to\s+sponsor|"
    r"cannot\s+sponsor|can\s*not\s+sponsor|do\s+not\s+sponsor|does\s+not\s+sponsor|"
    r"not\s+(?:able|eligible)\s+to\s+sponsor|must\s+(?:already\s+)?(?:have|hold|possess)\s+(?:the\s+)?(?:valid\s+)?(?:right\s+to\s+work|work\s+authorization)|"
    r"sponsorship\s+is\s+not\s+(?:available|offered|provided)|no\s+sponsorship\s+available)\b",
    re.I,
)
_JD_YES_SPONSOR_RE = re.compile(
    r"\b(visa\s+sponsorship|sponsor(?:s|ing)?\s+(?:visas?|work\s+permits?)|relocation\s+(?:package|support|assistance)|"
    r"blue\s+card|highly\s+skilled\s+migrant|critical\s+skills\s+(?:employment\s+)?permit|ind\s+recognized\s+sponsor)\b",
    re.I,
)

_NEWS_POS_RE = re.compile(
    r"\b(raises?|raised|funding|series\s+[a-f]|seed\s+round|secures?|invest|expands?|expansion|"
    r"opens?\s+(?:new\s+)?office|hiring(?!\s+freeze)|visa|relocat|amsterdam|dublin|berlin|london|madrid|growth)\b",
    re.I,
)
_NEWS_NEG_RE = re.compile(
    r"\b(layoffs?|laid\s+off|job\s+cuts?|cuts?\s+\d+%?\s+jobs?|hiring\s+freeze|restructur|"
    r"bankrupt|insolven|shutting\s+down|winding\s+down)\b",
    re.I,
)


def normalize_company_name(name: str) -> str:
    s = html.unescape(str(name or "")).lower()
    s = re.sub(r"\([^)]*\)", " ", s)
    s = _LEGAL_SUFFIX_RE.sub(" ", s)
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    return s


def _fetch_text(url: str, timeout: int = 12) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def fetch_nl_ind_sponsors(fetch_text_fn: Any = _fetch_text) -> set[str]:
    """Parse all organization names from the official Netherlands IND Public Register."""
    raw_html = fetch_text_fn(NL_IND_URL, timeout=15)
    cells = re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", raw_html, re.I | re.S)
    sponsors: set[str] = set()
    for cell in cells:
        txt = html.unescape(re.sub(r"<[^>]+>", " ", cell)).strip()
        if not txt or re.fullmatch(r"\d+", txt) or txt.lower() in ("organisation", "organization", "kvk number"):
            continue
        norm = normalize_company_name(txt)
        if len(norm) >= 2:
            sponsors.add(norm)
    return sponsors


def fetch_uk_gov_sponsors(fetch_text_fn: Any = _fetch_text) -> set[str]:
    """Fetch official UK Home Office Register of Licensed Sponsors (Skilled Worker)."""
    page_html = fetch_text_fn(UK_GOV_PAGE_URL, timeout=12)
    m = re.search(r'https://assets\.publishing\.service\.gov\.uk/[^\s"\']+\.csv', page_html, re.I)
    if not m:
        return set()
    csv_txt = fetch_text_fn(m.group(0), timeout=25)
    sponsors: set[str] = set()
    reader = csv.reader(io.StringIO(csv_txt))
    header = next(reader, None)
    for row in reader:
        if not row:
            continue
        org = row[0]
        route = row[4] if len(row) > 4 else ""
        if route and "skilled worker" not in route.lower() and "worker" not in route.lower():
            continue
        norm = normalize_company_name(org)
        if len(norm) >= 2:
            sponsors.add(norm)
    return sponsors


def load_or_refresh_registries(
    cache_path: Path = SPONSORS_CACHE_PATH,
    *,
    refresh: bool = True,
    max_age_days: int = 7,
    fetch_text_fn: Any = _fetch_text,
) -> dict[str, set[str]]:
    if cache_path.exists():
        try:
            cached = json.loads(cache_path.read_text(encoding="utf-8"))
            checked = cached.get("updated_at", "")
            if checked:
                dt = datetime.fromisoformat(checked.replace("Z", "+00:00"))
                age = (datetime.now(timezone.utc) - dt).days
                if not refresh or age < max_age_days:
                    return {
                        "nl_ind": set(cached.get("nl_ind", [])),
                        "uk_gov": set(cached.get("uk_gov", [])),
                    }
        except Exception:
            pass

    if not refresh:
        return {"nl_ind": set(), "uk_gov": set()}

    nl_set: set[str] = set()
    uk_set: set[str] = set()
    try:
        nl_set = fetch_nl_ind_sponsors(fetch_text_fn=fetch_text_fn)
    except Exception:
        pass
    try:
        uk_set = fetch_uk_gov_sponsors(fetch_text_fn=fetch_text_fn)
    except Exception:
        pass

    if nl_set or uk_set:
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_path.write_text(
            json.dumps(
                {
                    "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "nl_ind_count": len(nl_set),
                    "uk_gov_count": len(uk_set),
                    "nl_ind": sorted(nl_set),
                    "uk_gov": sorted(uk_set),
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
    return {"nl_ind": nl_set, "uk_gov": uk_set}


def check_registry_match(company: str, registries: dict[str, set[str]]) -> list[str]:
    norm = normalize_company_name(company)
    if not norm:
        return []
    hits: list[str] = []
    if norm in registries.get("nl_ind", set()):
        hits.append("NL IND Recognized Sponsor")
    if norm in registries.get("uk_gov", set()):
        hits.append("UK Licensed Skilled Worker Sponsor")
    return hits


def fetch_company_news(company: str, fetch_text_fn: Any = _fetch_text) -> list[dict[str, str]]:
    """Fetch recent news headlines for a company via Google News RSS."""
    q = urllib.parse.quote(f'"{company}" (funding OR raises OR hiring OR expansion OR layoffs OR "hiring freeze")')
    url = f"https://news.google.com/rss/search?q={q}&hl=en-US&gl=US&ceid=US:en"
    try:
        xml_txt = fetch_text_fn(url, timeout=8)
        root = ET.fromstring(xml_txt)
    except Exception:
        return []
    items: list[dict[str, str]] = []
    for item in root.findall(".//item")[:5]:
        title = html.unescape((item.findtext("title") or "").strip())
        link = (item.findtext("link") or "").strip()
        pub = (item.findtext("pubDate") or "").strip()
        if title and company.lower().split()[0] in title.lower():
            items.append({"title": title, "link": link, "published": pub[:22]})
    return items


def fetch_recent_sponsor_news(fetch_text_fn: Any = _fetch_text) -> list[dict[str, str]]:
    """Fetch recent news about companies hiring internationally / visa sponsorship / funding in Europe."""
    queries = [
        ("Europe Visa & Expansion News", '"visa sponsorship" OR "relocation" startup hiring Europe 2026'),
        ("NL / DE / IE Hiring & Funding", '(Amsterdam OR Berlin OR Dublin OR Madrid) startup raises hiring 2026'),
    ]
    out: list[dict[str, str]] = []
    for label, raw_q in queries:
        url = f"https://news.google.com/rss/search?q={urllib.parse.quote(raw_q)}&hl=en-US&gl=US&ceid=US:en"
        try:
            root = ET.fromstring(fetch_text_fn(url, timeout=8))
            for item in root.findall(".//item")[:10]:
                title = html.unescape((item.findtext("title") or "").strip())
                link = (item.findtext("link") or "").strip()
                pub = (item.findtext("pubDate") or "").strip()
                if title and link:
                    out.append({"source": label, "region": "Europe / Visa", "title": title, "link": link, "published": pub[:22]})
        except Exception:
            continue
    return out[:20]


def analyze_companies_visa_outlook(
    company_metas: list[dict[str, Any]],
    registries: dict[str, set[str]],
    *,
    fetch_news: bool = True,
    fetch_text_fn: Any = _fetch_text,
    max_news_companies: int = 45,
) -> dict[str, dict[str, Any]]:
    """Analyze each company via Official Sponsor Registries + Live News + Stage/Capital Capacity."""
    news_map: dict[str, list[dict[str, str]]] = {}
    targets = company_metas[:max_news_companies] if fetch_news else []
    if targets:
        with ThreadPoolExecutor(max_workers=10) as pool:
            futs = {pool.submit(fetch_company_news, m["Company"], fetch_text_fn): m["Company"] for m in targets}
            for fut, cname in futs.items():
                try:
                    news_map[cname] = fut.result()
                except Exception:
                    news_map[cname] = []

    analysis: dict[str, dict[str, Any]] = {}
    for m in company_metas:
        cname = str(m.get("Company") or "")
        layer = str(m.get("Company Layer") or "Startup")
        stage = str(m.get("Stage") or "")
        tsize_raw = str(m.get("Team Size") or "")
        tsize = int(tsize_raw) if tsize_raw.isdigit() else 0
        reg_hits = check_registry_match(cname, registries)
        headlines = news_map.get(cname, [])

        pos_news = [h for h in headlines if _NEWS_POS_RE.search(h["title"])]
        neg_news = [h for h in headlines if _NEWS_NEG_RE.search(h["title"])]

        is_established = "Visa Sponsor" in layer or tsize >= 80 or any(
            k in stage.lower() for k in ("series b", "series c", "series d", "growth", "public", "scaleup")
        )
        is_funded_series_a = any(k in stage.lower() for k in ("series a", "series b", "series c")) or bool(pos_news)

        if neg_news:
            company_verdict = "Sponsorship Risk (Layoffs/Freeze in News)"
            can_sponsor = "Caution"
        elif reg_hits:
            company_verdict = f"Confirmed Past Sponsor ({' & '.join(reg_hits)})"
            can_sponsor = "Yes (Verified)"
        elif is_established or is_funded_series_a:
            company_verdict = "Likely Can Sponsor (Funded / Growth Stage)"
            can_sponsor = "Likely"
        else:
            company_verdict = "Uncertain (Early Seed — Check EOR / Local Permit)"
            can_sponsor = "Uncertain"

        evidence_parts: list[str] = []
        if reg_hits:
            evidence_parts.append("Registry: " + ", ".join(reg_hits))
        if pos_news:
            evidence_parts.append("News (+): " + pos_news[0]["title"][:95])
        if neg_news:
            evidence_parts.append("News (!): " + neg_news[0]["title"][:95])
        if not evidence_parts:
            evidence_parts.append(f"Stage: {stage or 'Seed'} • Team: {tsize or 'N/A'}")

        analysis[cname.lower()] = {
            "company": cname,
            "registry_hits": reg_hits,
            "news_headlines": headlines[:3],
            "has_layoff_risk": bool(neg_news),
            "has_growth_news": bool(pos_news),
            "can_sponsor": can_sponsor,
            "company_visa_verdict": company_verdict,
            "visa_evidence": " | ".join(evidence_parts),
        }
    return analysis


def evaluate_job_visa_fit(
    jd_plain: str,
    geo_fit: str,
    company_intel: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Combine JD sponsorship clauses with company-level registry + news analysis."""
    text = jd_plain or ""
    jd_blocks_visa = bool(_JD_NO_SPONSOR_RE.search(text))
    jd_mentions_visa = bool(_JD_YES_SPONSOR_RE.search(text)) and not jd_blocks_visa
    intel = company_intel or {}

    if jd_blocks_visa:
        return {
            "Visa Verdict": "No Sponsorship (JD Blocked)",
            "Can Sponsor": "No",
            "Visa Evidence": "JD states no visa sponsorship / existing right to work required",
            "visa_blocked": True,
            "visa_score_delta": -1.6,
        }

    comp_verdict = str(intel.get("company_visa_verdict") or "Uncertain")
    can_sponsor = str(intel.get("can_sponsor") or "Uncertain")
    evidence = str(intel.get("visa_evidence") or "")

    if jd_mentions_visa and not intel.get("has_layoff_risk"):
        return {
            "Visa Verdict": f"Explicit JD Visa/Relocation ({can_sponsor})",
            "Can Sponsor": "Yes",
            "Visa Evidence": f"JD mentions visa/relocation • {evidence}".strip(" •"),
            "visa_blocked": False,
            "visa_score_delta": 0.35,
        }
    if intel.get("registry_hits") and not intel.get("has_layoff_risk"):
        return {
            "Visa Verdict": comp_verdict,
            "Can Sponsor": "Yes (Verified)",
            "Visa Evidence": evidence,
            "visa_blocked": False,
            "visa_score_delta": 0.3,
        }
    if intel.get("has_layoff_risk"):
        return {
            "Visa Verdict": comp_verdict,
            "Can Sponsor": "Caution",
            "Visa Evidence": evidence,
            "visa_blocked": False,
            "visa_score_delta": -0.5,
        }
    if geo_fit == "India / APAC":
        return {
            "Visa Verdict": "No Visa Needed (India)",
            "Can Sponsor": "N/A (India)",
            "Visa Evidence": evidence or "Eligible to work in India without sponsorship",
            "visa_blocked": False,
            "visa_score_delta": 0.2,
        }
    if geo_fit == "Worldwide / Anywhere":
        return {
            "Visa Verdict": "Remote / EOR Possible",
            "Can Sponsor": "Likely (Remote/EOR)",
            "Visa Evidence": evidence or "Worldwide remote / EOR contractor or local permit",
            "visa_blocked": False,
            "visa_score_delta": 0.15,
        }
    return {
        "Visa Verdict": comp_verdict,
        "Can Sponsor": can_sponsor,
        "Visa Evidence": evidence,
        "visa_blocked": False,
        "visa_score_delta": 0.1 if can_sponsor == "Likely" else -0.1,
    }
