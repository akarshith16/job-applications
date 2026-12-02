"""Live startup & ATS pipeline with experience-matched role scoring."""

from __future__ import annotations

import html
import json
import re
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from matcher import evaluate_role_for_candidate, load_profile
from visa_intel import (
    analyze_companies_visa_outlook,
    evaluate_job_visa_fit,
    fetch_recent_sponsor_news,
    load_or_refresh_registries,
)

USER_AGENT = "Startup-Role-Radar-Bot/1.0 (+https://github.com/akarshith16)"
DEFAULT_TIMEOUT = 8

_SAL_RE = re.compile(
    r"(?P<sym>[$€£])\s*(?P<lo>\d{2,3}(?:,\d{3})+|\d{2,3}\s*[kK])\s*(?:-|–|—|to)\s*(?P<sym2>[$€£])?\s*(?P<hi>\d{2,3}(?:,\d{3})+|\d{2,3}\s*[kK])"
)
_FUNDING_RE = re.compile(r"\b(raises?|raised|secures?|secured|closes?|seed|series\s+[abc]|funding|[$€£]\d+(?:\.\d+)?[mb])\b", re.I)
_COMPANY_HEADLINE_RE = re.compile(r"^([A-Z][A-Za-z0-9.\- ]{1,32}?)\s+(?:raises?|secures?|closes?|lands?|nabs?)\b")
_AMOUNT_RE = re.compile(r"([$€£]\s*\d+(?:\.\d+)?\s*(?:M|Mn|million|B|Bn|billion|k))\b", re.I)
_STAGE_RE = re.compile(r"\b(Pre-Seed|Seed|Series\s+[A-E])\b", re.I)


def _fetch_text(url: str, timeout: int = DEFAULT_TIMEOUT) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def _fetch_json(url: str, timeout: int = DEFAULT_TIMEOUT) -> Any:
    return json.loads(_fetch_text(url, timeout=timeout))


def _strip_html(raw: str) -> str:
    txt = html.unescape(raw or "")
    txt = re.sub(r"<[^>]+>", " ", txt)
    return " ".join(html.unescape(txt).split()).strip()


def classify_size_tier(team_size: int | None) -> str:
    n = int(team_size or 0)
    if n <= 0:
        return "Seed / Early"
    if n <= 10:
        return "True Founding (1–10)"
    if n <= 30:
        return "Early Seed (11–30)"
    if n <= 100:
        return "Series A/B (31–100)"
    return "Scaleup (100+)"


def _parse_sal_tok(tok: str) -> int | None:
    s = tok.replace(",", "").strip().lower()
    mult = 1000 if s.endswith("k") else 1
    try:
        val = int(round(float(s.rstrip("k").strip()) * mult))
        return val if 20_000 <= val <= 900_000 else None
    except ValueError:
        return None


def _fmt_k(lo: int, hi: int | None, cur: str = "$") -> str:
    if hi and hi > lo:
        return f"{cur}{lo // 1000}k–{cur}{hi // 1000}k"
    return f"{cur}{lo // 1000}k"


def extract_comp(text: str, ashby_comp: Any = None) -> str:
    sal_str = ""
    if isinstance(ashby_comp, dict):
        for comp in ashby_comp.get("summaryComponents") or []:
            if isinstance(comp, dict) and str(comp.get("compensationType") or "").lower() == "salary":
                lo, hi = comp.get("minValue"), comp.get("maxValue")
                if lo:
                    code = str(comp.get("currencyCode") or "").upper()
                    cur = "€" if code == "EUR" else ("£" if code == "GBP" else "$")
                    sal_str = _fmt_k(int(lo), int(hi) if hi else None, cur)
                    break
        if not sal_str:
            for k in ("scrapeableCompensationSalarySummary", "compensationTierSummary"):
                raw = str(ashby_comp.get(k) or "")
                m = _SAL_RE.search(raw)
                if m:
                    lo, hi = _parse_sal_tok(m.group("lo")), _parse_sal_tok(m.group("hi"))
                    if lo and hi:
                        sal_str = _fmt_k(lo, hi, m.group("sym"))
                        break

    plain = _strip_html(text)
    if not sal_str and plain:
        for m in _SAL_RE.finditer(plain):
            lo, hi = _parse_sal_tok(m.group("lo")), _parse_sal_tok(m.group("hi"))
            if lo and hi:
                ctx = plain[max(0, m.start() - 35): min(len(plain), m.end() + 35)].lower()
                if any(b in ctx for b in ("stipend", "funding", "valuation", "raised", "budget", "revenue")):
                    continue
                sal_str = _fmt_k(lo, hi, m.group("sym"))
                break

    has_eq = "equity" in plain.lower() or "stock option" in plain.lower() or "esop" in plain.lower()
    if sal_str and has_eq:
        return f"{sal_str} + Equity"
    return sal_str or ("Equity Disclosed" if has_eq else "")


def infer_work_mode_geo(location: str, description: str = "", *, is_remote: bool = False, workplace_type: str = "") -> tuple[str, str]:
    loc_low = (location or "").strip().lower()
    wp = (workplace_type or "").strip().lower()
    desc_low = _strip_html(description).lower()

    if wp == "remote" or is_remote or "remote" in loc_low or "anywhere" in loc_low:
        mode = "Remote"
    elif wp == "hybrid" or "hybrid" in loc_low:
        mode = "Hybrid"
    else:
        mode = "Onsite"

    us_auth_phrases = (
        "authorized to work in the united states",
        "authorized to work in the u.s",
        "us work authorization",
        "u.s. work authorization",
        "eligible to work in the us",
        "eligible to work in the united states",
        "must reside in the u.s",
        "must be located in the united states",
        "united states only",
        "without visa sponsorship",
    )
    is_us_loc = bool(
        re.search(r"\b(us only|united states only|usa only|remote\s*[-–/,]\s*us|remote\s+in\s+the\s+us|remote\s*\(us\)|us\s*[-–/]\s*remote|remote\s+us|amer\b|north\s+america)\b", loc_low)
        or re.search(r"(,\s*us\b|united states|\busa\b)", loc_low)
        or re.search(r",\s*(ca|ny|tx|wa|ma|il|co|ga|va|nc|fl|pa|oh|az|nj)\b", loc_low)
        or re.search(r"\b(california|new york|texas|washington|massachusetts|illinois|colorado|georgia|virginia|north carolina|florida|charlotte|san francisco|austin|seattle|boston|chicago|atlanta|denver|miami)\b", loc_low)
    )
    is_non_target_intl = bool(
        re.search(r"\b(mexico|cdmx|latam|brazil|argentina|chile|colombia|japan|tokyo|korea|seoul|australia|sydney|melbourne)\b", loc_low)
    )
    is_eu_loc = bool(
        re.search(
            r"\b(spain|madrid|barcelona|netherlands|amsterdam|rotterdam|germany|berlin|munich|frankfurt|"
            r"ireland|dublin|uk|united kingdom|london|paris|france|europe|emea|eu|zurich|switzerland|"
            r"portugal|lisbon|stockholm|copenhagen|italy|milan)\b",
            loc_low,
        )
    )
    is_india_loc = bool(
        re.search(r"\b(india|bengaluru|bangalore|mumbai|delhi|hyderabad|pune|chennai|kochi|cochin)\b", loc_low)
    )

    if any(p in desc_low for p in us_auth_phrases) or (mode == "Remote" and is_us_loc and "anywhere" not in loc_low and not is_eu_loc) or (mode == "Remote" and re.search(r"location:\s*remote\s*\(?\s*us\b", desc_low[:350])):
        geo = "US Work Auth Only"
    elif is_non_target_intl and not is_eu_loc and not is_india_loc:
        geo = "Non-Target Region"
    elif is_eu_loc:
        geo = "EMEA / Europe"
    elif is_india_loc:
        geo = "India / APAC"
    elif mode == "Remote" and any(k in loc_low for k in ("anywhere", "worldwide", "global", "distributed", "remote")) and not is_us_loc:
        geo = "Worldwide / Anywhere"
    elif is_us_loc or any(k in loc_low for k in ("canada", "toronto", "san francisco", "new york", "seattle", "austin", "boston")):
        geo = "US / Americas" if mode == "Remote" else "US Hub / Onsite"
    else:
        geo = "Startup Hub / Onsite" if mode != "Remote" else "Worldwide / Anywhere"
    return mode, geo


def _parse_date(val: Any) -> str:
    if isinstance(val, (int, float)):
        ts = float(val) / 1000.0 if val > 1e11 else float(val)
        return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d")
    if isinstance(val, str):
        m = re.match(r"(\d{4}-\d{2}-\d{2})", val.strip())
        if m:
            return m.group(1)
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _build_scored_job(
    meta: dict[str, Any],
    title: str,
    loc: str,
    link: str,
    posted: str,
    source: str,
    desc_raw: str,
    ashby_comp: Any = None,
    *,
    is_remote: bool = False,
    workplace_type: str = "",
    profile: dict[str, Any] | None = None,
) -> dict[str, Any]:
    plain = _strip_html(desc_raw)
    comp = extract_comp(desc_raw, ashby_comp)
    mode, geo = infer_work_mode_geo(loc, desc_raw, is_remote=is_remote, workplace_type=workplace_type)
    tsize = int(meta.get("team_size") or 0)

    row: dict[str, Any] = {
        "Company": str(meta["organization"]),
        "Company Layer": str(meta.get("company_layer") or "Startup"),
        "Role/Title": title,
        "Stage": str(meta.get("stage") or "Seed"),
        "Batch / Round": str(meta.get("batch") or meta.get("stage") or "Seed"),
        "VC Backers": str(meta.get("vc_backers") or "Y Combinator"),
        "Team Size": str(tsize) if tsize else "N/A",
        "Size Tier": classify_size_tier(tsize),
        "Industry": str(meta.get("industry") or ""),
        "One-Liner": str(meta.get("one_liner") or "")[:160],
        "Salary / Equity": comp,
        "Location": loc or ("Remote" if mode == "Remote" else "Startup Hub"),
        "Work Mode": mode,
        "Geo Scope": geo,
        "Posted Date": posted,
        "Application Link": link,
        "Source": source,
    }
    scored = evaluate_role_for_candidate(row, desc_plain=plain, profile=profile)
    row.update(scored)
    # Keep a short plain-text snippet for UI tailoring modal and full plain text only if pre-matched
    row["jd_snippet"] = " ".join(plain.split())[:420]
    if row.get("is_matched"):
        row["_desc_plain"] = plain
    return row


def fetch_ashby_startup(board: dict[str, Any], fetch_json: Any = _fetch_json, profile: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    slug = board["slug"]
    data = fetch_json(f"https://api.ashbyhq.com/posting-api/job-board/{slug}?includeCompensation=true")
    out: list[dict[str, Any]] = []
    for job in (data.get("jobs", []) if isinstance(data, dict) else []):
        if not isinstance(job, dict) or job.get("isListed") is False:
            continue
        title = html.unescape(str(job.get("title") or "")).strip()
        link = str(job.get("jobUrl") or job.get("applyUrl") or "").strip()
        if not title or not link.startswith(("http://", "https://")):
            continue
        loc = html.unescape(str(job.get("location") or ""))
        desc = str(job.get("descriptionPlain") or job.get("descriptionHtml") or "")
        out.append(
            _build_scored_job(
                board,
                title,
                loc,
                link,
                _parse_date(job.get("publishedAt")),
                "Ashby",
                desc,
                job.get("compensation"),
                is_remote=bool(job.get("isRemote")),
                workplace_type=str(job.get("workplaceType") or ""),
                profile=profile,
            )
        )
    return out


def fetch_greenhouse_startup(board: dict[str, Any], fetch_json: Any = _fetch_json, profile: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    slug = board["slug"]
    data = fetch_json(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs?content=true")
    out: list[dict[str, Any]] = []
    for job in (data.get("jobs", []) if isinstance(data, dict) else []):
        title = html.unescape(str(job.get("title") or "")).strip()
        link = str(job.get("absolute_url") or "").strip()
        if not title or not link.startswith(("http://", "https://")):
            continue
        loc = html.unescape(str((job.get("location") or {}).get("name") or ""))
        desc = str(job.get("content") or "")
        out.append(
            _build_scored_job(
                board,
                title,
                loc,
                link,
                _parse_date(job.get("updated_at") or job.get("first_published")),
                "Greenhouse",
                desc,
                profile=profile,
            )
        )
    return out


def fetch_lever_startup(board: dict[str, Any], fetch_json: Any = _fetch_json, profile: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    slug = board["slug"]
    data = fetch_json(f"https://api.lever.co/v0/postings/{slug}?mode=json")
    out: list[dict[str, Any]] = []
    for job in (data if isinstance(data, list) else []):
        if not isinstance(job, dict):
            continue
        title = html.unescape(str(job.get("text") or "")).strip()
        link = str(job.get("hostedUrl") or job.get("applyUrl") or "").strip()
        if not title or not link.startswith(("http://", "https://")):
            continue
        loc = html.unescape(str((job.get("categories") or {}).get("location") or ""))
        desc = str(job.get("descriptionPlain") or job.get("description") or "")
        out.append(
            _build_scored_job(
                board,
                title,
                loc,
                link,
                _parse_date(job.get("createdAt")),
                "Lever",
                desc,
                workplace_type=str(job.get("workplaceType") or ""),
                profile=profile,
            )
        )
    return out


def fetch_workable_startup(board: dict[str, Any], fetch_json: Any = _fetch_json, profile: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    slug = board["slug"]
    data = fetch_json(f"https://apply.workable.com/api/v1/widget/accounts/{slug}")
    out: list[dict[str, Any]] = []
    for job in (data.get("jobs", []) if isinstance(data, dict) else []):
        title = html.unescape(str(job.get("title") or "")).strip()
        link = str(job.get("url") or job.get("shortlink") or "").strip()
        if not title or not link.startswith(("http://", "https://")):
            continue
        loc = ", ".join(p for p in (str(job.get("city") or ""), str(job.get("country") or "")) if p) or "Remote"
        out.append(
            _build_scored_job(
                board,
                title,
                loc,
                link,
                _parse_date(job.get("published_on")),
                "Workable",
                str(job.get("department") or ""),
                is_remote=bool(job.get("telecommuting")),
                profile=profile,
            )
        )
    return out


def _domain_stem(website: str) -> str:
    try:
        host = urllib.parse.urlparse(website).netloc.lower().lstrip("www.")
        return re.sub(r"[^a-z0-9-]", "", host.split(".")[0])
    except Exception:
        return ""


def _probe_multi_ats(meta: dict[str, Any], fetch_json: Any, profile: dict[str, Any] | None = None) -> tuple[str, str, list[dict[str, Any]]]:
    slugs: list[str] = []
    if meta.get("slug"):
        slugs.append(str(meta["slug"]))
    stem = _domain_stem(str(meta.get("website") or ""))
    if stem and stem not in slugs:
        slugs.append(stem)

    for cand in slugs:
        for ats_name, fn, base_url in (
            ("Ashby (Auto-Discovered)", fetch_ashby_startup, f"https://jobs.ashbyhq.com/{cand}"),
            ("Greenhouse (Auto-Discovered)", fetch_greenhouse_startup, f"https://boards.greenhouse.io/{cand}"),
        ):
            try:
                jobs = fn({**meta, "slug": cand}, fetch_json=fetch_json, profile=profile)
                if jobs:
                    return ats_name, base_url, jobs
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, ValueError, OSError):
                pass

    for cand in slugs[:1]:
        for ats_name, fn, base_url in (
            ("Lever (Auto-Discovered)", fetch_lever_startup, f"https://jobs.lever.co/{cand}"),
            ("Workable (Auto-Discovered)", fetch_workable_startup, f"https://apply.workable.com/{cand}"),
        ):
            try:
                jobs = fn({**meta, "slug": cand}, fetch_json=fetch_json, profile=profile)
                if jobs:
                    return ats_name, base_url, jobs
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, ValueError, OSError):
                pass
    return "", "", []


def fetch_yc_oss_startups(cfg: dict[str, Any], fetch_json: Any = _fetch_json, profile: dict[str, Any] | None = None) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    if not cfg.get("enabled", True):
        return [], []
    all_yc = fetch_json(cfg["hiring_url"])
    batches = [str(b) for b in cfg.get("batches_include", ["2023", "2024", "2025", "2026", "2027"])]
    max_team = int(cfg.get("max_team_size", 120))

    selected: list[dict[str, Any]] = []
    for c in (all_yc if isinstance(all_yc, list) else []):
        batch = str(c.get("batch") or "")
        tsize = int(c.get("team_size") or 0)
        if any(b in batch for b in batches) and (tsize == 0 or tsize <= max_team):
            selected.append(c)

    selected.sort(key=lambda c: (int(c.get("launched_at") or 0), -int(c.get("team_size") or 999)), reverse=True)
    probe_cap = int(cfg.get("probe_ats_limit", 350))
    team_cap = int(cfg.get("probe_team_size_cap", 100))
    probe_targets = [c for c in selected if int(c.get("team_size") or 0) <= team_cap][:probe_cap]

    jobs: list[dict[str, Any]] = []
    discovered: dict[str, tuple[str, str]] = {}

    def _run_probe(comp: dict[str, Any]) -> tuple[str, str, str, list[dict[str, Any]]]:
        slug = str(comp.get("slug") or "").strip()
        meta = {
            "slug": slug,
            "organization": comp.get("name") or slug,
            "vc_backers": "Y Combinator",
            "stage": comp.get("stage") or "Seed",
            "batch": comp.get("batch") or "YC",
            "team_size": comp.get("team_size") or 0,
            "industry": ", ".join((comp.get("industries") or [])[:2]) or str(comp.get("industry") or "Tech / AI"),
            "website": comp.get("website") or "",
            "one_liner": comp.get("one_liner") or "",
        }
        ats, curl, found = _probe_multi_ats(meta, fetch_json, profile=profile)
        return slug, ats, curl, found

    with ThreadPoolExecutor(max_workers=22) as pool:
        for slug, ats, curl, found in pool.map(_run_probe, probe_targets):
            if found:
                discovered[slug] = (ats, curl)
                jobs.extend(found)

    directory_entries: list[dict[str, Any]] = []
    for c in selected:
        slug = str(c.get("slug") or "")
        website = str(c.get("website") or "").strip()
        yc_url = str(c.get("url") or f"https://www.ycombinator.com/companies/{slug}").strip()
        ats, career = discovered.get(slug, ("YC Work at a Startup", f"{yc_url}#jobs"))
        directory_entries.append(
            {
                "Company": str(c.get("name") or slug),
                "Company Layer": "Startup",
                "Batch / Round": str(c.get("batch") or "YC"),
                "Stage": str(c.get("stage") or "Early"),
                "VC Backers": "Y Combinator",
                "Team Size": str(c.get("team_size") or "N/A"),
                "Size Tier": classify_size_tier(c.get("team_size")),
                "Industry": ", ".join((c.get("industries") or [])[:2]) or str(c.get("industry") or "Tech / AI"),
                "One-Liner": str(c.get("one_liner") or "")[:160],
                "ATS Source": ats,
                "Region": "Global / YC",
                "Website": website if website.startswith(("http://", "https://")) else yc_url,
                "Career Link": career,
                "Source URL": yc_url,
            }
        )
    return directory_entries, jobs


def fetch_hn_hiring(cfg: dict[str, Any], fetch_json: Any = _fetch_json) -> list[dict[str, str]]:
    if not cfg.get("enabled", True):
        return []
    search = fetch_json(cfg["search_url"])
    hits = search.get("hits", []) if isinstance(search, dict) else []
    if not hits:
        return []
    story_id = hits[0].get("objectID")
    story_title = str(hits[0].get("title") or "Ask HN: Who is hiring?")
    item = fetch_json(cfg["item_url_template"].format(id=story_id))
    out: list[dict[str, str]] = []
    relevance_kw = (
        "operations", "bizops", "strategy", "solutions", "product", "analyst", "analytics",
        "founder", "chief of staff", "climate", "supply chain", "europe", "madrid", "berlin",
        "amsterdam", "london", "india", "remote", "ai", "seed", "series a", "yc",
    )
    for ch in (item.get("children") or []):
        raw = str(ch.get("text") or "")
        if not raw:
            continue
        plain = " ".join(_strip_html(raw).split())
        low = plain.lower()
        if not any(k in low for k in relevance_kw):
            continue
        cid = ch.get("id")
        first_line = plain.split("|")[0][:120].strip() if "|" in plain else plain[:120]
        email_m = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", plain)
        out.append(
            {
                "thread": story_title,
                "author": str(ch.get("author") or "founder"),
                "headline": first_line,
                "snippet": plain[:260],
                "email": email_m.group(0) if email_m else "",
                "hn_url": f"https://news.ycombinator.com/item?id={cid}",
                "created_at": _parse_date(ch.get("created_at")),
            }
        )
        if len(out) >= int(cfg.get("max_items", 40)):
            break
    return out


def extract_funding_company_hint(title: str) -> str:
    m = _COMPANY_HEADLINE_RE.match((title or "").strip())
    return m.group(1).strip() if m else ""


def extract_funding_amount_stage(title: str) -> tuple[str, str]:
    amt_m = _AMOUNT_RE.search(title or "")
    stg_m = _STAGE_RE.search(title or "")
    amt = re.sub(r"\s+", "", amt_m.group(1)).replace("million", "M").replace("billion", "B") if amt_m else ""
    stg = stg_m.group(1).title() if stg_m else ""
    return amt, stg


def fetch_funding_rss(feeds: list[dict[str, str]], fetch_text: Any = _fetch_text) -> list[dict[str, str]]:
    articles: list[dict[str, str]] = []
    for feed in feeds:
        try:
            xml_txt = fetch_text(feed["url"])
            root = ET.fromstring(xml_txt)
        except Exception:
            continue
        for item in root.findall(".//item")[:20]:
            title = html.unescape((item.findtext("title") or "").strip())
            link = (item.findtext("link") or "").strip()
            pub = (item.findtext("pubDate") or "").strip()
            if not title or not link.startswith(("http://", "https://")) or not _FUNDING_RE.search(title):
                continue
            amt, stg = extract_funding_amount_stage(title)
            articles.append(
                {
                    "source": feed["name"],
                    "region": feed["region"],
                    "company_hint": extract_funding_company_hint(title),
                    "amount_label": amt,
                    "round_stage": stg,
                    "title": title,
                    "link": link,
                    "published": pub[:22],
                }
            )
    return articles[:60]


def sync_all_startups(
    sources_path: Path,
    fetch_json: Any = _fetch_json,
    fetch_text: Any = _fetch_text,
    profile: dict[str, Any] | None = None,
    registries: dict[str, set[str]] | None = None,
    fetch_visa_news: bool = True,
) -> dict[str, Any]:
    prof = profile or load_profile()
    cfg = json.loads(sources_path.read_text(encoding="utf-8"))
    raw_jobs: list[dict[str, Any]] = []
    curated_dir: list[dict[str, Any]] = []
    warnings: list[str] = []

    board_specs: list[tuple[str, Any, dict[str, Any]]] = []
    for key, label, fn in (
        ("ashby_boards", "Ashby", fetch_ashby_startup),
        ("greenhouse_boards", "Greenhouse", fetch_greenhouse_startup),
        ("lever_boards", "Lever", fetch_lever_startup),
        ("workable_boards", "Workable", fetch_workable_startup),
    ):
        for b in cfg.get(key, []):
            board_specs.append((label, fn, b))

    for ats_name, _, b in board_specs:
        slug = b["slug"]
        default_career = (
            f"https://jobs.ashbyhq.com/{slug}"
            if ats_name == "Ashby"
            else (
                f"https://boards.greenhouse.io/{slug}"
                if ats_name == "Greenhouse"
                else (f"https://jobs.lever.co/{slug}" if ats_name == "Lever" else f"https://apply.workable.com/{slug}")
            )
        )
        curated_dir.append(
            {
                "Company": b["organization"],
                "Company Layer": b.get("company_layer") or "Startup",
                "Batch / Round": b.get("batch") or b.get("stage") or "Seed",
                "Stage": b.get("stage") or "Seed",
                "VC Backers": b.get("vc_backers") or "Top Tier VC",
                "Team Size": str(b.get("team_size") or "N/A"),
                "Size Tier": classify_size_tier(b.get("team_size")),
                "Industry": b.get("industry") or "AI / B2B / Tech",
                "One-Liner": b.get("one_liner") or "",
                "ATS Source": ats_name,
                "Region": b.get("region") or "Europe / Global",
                "Website": b.get("website") or "",
                "Career Link": b.get("career_url") or default_career,
                "Source URL": b.get("website") or "",
            }
        )

    with ThreadPoolExecutor(max_workers=14) as pool:
        futs = {pool.submit(fn, b, fetch_json=fetch_json, profile=prof): f"{ats}:{b['slug']}" for ats, fn, b in board_specs}
        for fut, tag in futs.items():
            try:
                raw_jobs.extend(fut.result())
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, ValueError, OSError) as exc:
                warnings.append(f"{tag}: {exc}")

    yc_dir: list[dict[str, Any]] = []
    try:
        yc_dir, yc_jobs = fetch_yc_oss_startups(cfg.get("yc_oss") or {}, fetch_json=fetch_json, profile=prof)
        raw_jobs.extend(yc_jobs)
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, ValueError, OSError) as exc:
        warnings.append(f"yc_oss: {exc}")

    hn_posts: list[dict[str, str]] = []
    try:
        hn_posts = fetch_hn_hiring(cfg.get("hn_hiring") or {}, fetch_json=fetch_json)
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, ValueError, OSError) as exc:
        warnings.append(f"hn_hiring: {exc}")

    funding_news = fetch_funding_rss(cfg.get("funding_rss") or [], fetch_text=fetch_text)

    seen_names = {c["Company"].strip().lower() for c in [*curated_dir, *yc_dir]}
    news_targets = []
    for art in funding_news[:30]:
        cname = art.get("company_hint", "")
        if cname and cname.lower() not in seen_names:
            slug = re.sub(r"[^a-z0-9]", "", cname.lower())
            if len(slug) >= 3:
                news_targets.append((cname, slug, art))

    def _probe_news(item: tuple[str, str, dict[str, str]]):
        cname, slug, art = item
        round_label = " ".join(p for p in (art.get("amount_label", ""), art.get("round_stage", "")) if p).strip() or "Fresh Round"
        meta = {
            "slug": slug,
            "organization": cname,
            "vc_backers": art["source"],
            "stage": art.get("round_stage") or "Freshly Funded",
            "batch": round_label,
            "team_size": 25,
            "industry": art["region"],
            "one_liner": art["title"][:140],
            "website": art["link"],
        }
        ats, curl, found = _probe_multi_ats(meta, fetch_json, profile=prof)
        return cname, round_label, ats, curl, art, found

    with ThreadPoolExecutor(max_workers=10) as pool:
        for cname, round_label, ats, curl, art, found in pool.map(_probe_news, news_targets):
            if found:
                raw_jobs.extend(found)
                curated_dir.append(
                    {
                        "Company": cname,
                        "Company Layer": "Startup",
                        "Batch / Round": round_label,
                        "Stage": art.get("round_stage") or "Freshly Funded",
                        "VC Backers": art["source"],
                        "Team Size": "~25",
                        "Size Tier": "Early Seed (11–30)",
                        "Industry": art["region"],
                        "One-Liner": art["title"][:140],
                        "ATS Source": ats,
                        "Region": art["region"],
                        "Website": art["link"],
                        "Career Link": curl,
                        "Source URL": art["link"],
                    }
                )

    seen_jobs: set[str] = set()
    dedup_raw: list[dict[str, Any]] = []
    for j in raw_jobs:
        lk = j["Application Link"].strip().rstrip("/").lower()
        if lk in seen_jobs:
            continue
        seen_jobs.add(lk)
        dedup_raw.append(j)

    seen_orgs: set[str] = set()
    merged_dir: list[dict[str, Any]] = []
    for d in [*curated_dir, *yc_dir]:
        key = d["Company"].strip().lower()
        if key in seen_orgs:
            continue
        seen_orgs.add(key)
        merged_dir.append(d)

    # Layer 2 & 3: Official Visa Sponsor Registries + Live Company News Analysis
    reg = registries if registries is not None else load_or_refresh_registries(refresh=True, fetch_text_fn=fetch_text)
    pre_matched = [j for j in dedup_raw if j.get("is_matched")]
    active_org_keys = {str(j["Company"]).strip().lower() for j in pre_matched}
    active_company_metas = [d for d in merged_dir if d["Company"].strip().lower() in active_org_keys]
    company_visa_map = analyze_companies_visa_outlook(
        active_company_metas,
        reg,
        fetch_news=fetch_visa_news,
        fetch_text_fn=fetch_text,
    )

    # Enrich directory entries with visa intelligence
    for d in merged_dir:
        intel = company_visa_map.get(d["Company"].strip().lower())
        if not intel:
            # Quick registry-only check for non-active directory companies
            from visa_intel import check_registry_match
            rh = check_registry_match(d["Company"], reg)
            d["Visa Verdict"] = f"Confirmed Past Sponsor ({' & '.join(rh)})" if rh else ("Likely Can Sponsor" if "Visa Sponsor" in d.get("Company Layer", "") else "Uncertain (Seed)")
            d["Can Sponsor"] = "Yes (Verified)" if rh else ("Likely" if "Visa Sponsor" in d.get("Company Layer", "") else "Uncertain")
            d["Visa Evidence"] = "Registry: " + ", ".join(rh) if rh else f"Stage: {d.get('Stage', '')}"
        else:
            d["Visa Verdict"] = intel["company_visa_verdict"]
            d["Can Sponsor"] = intel["can_sponsor"]
            d["Visa Evidence"] = intel["visa_evidence"]

    # Re-evaluate each pre-matched role with JD + Company Visa Intelligence
    matched_jobs: list[dict[str, Any]] = []
    for j in pre_matched:
        plain = j.pop("_desc_plain", "")
        intel = company_visa_map.get(str(j["Company"]).strip().lower())
        vinfo = evaluate_job_visa_fit(plain, str(j.get("Geo Fit") or ""), intel)
        rescored = evaluate_role_for_candidate(j, desc_plain=plain, profile=prof, visa_info=vinfo)
        j.update(rescored)
        if j.get("is_matched"):
            matched_jobs.append(j)

    matched_jobs.sort(
        key=lambda x: (float(x.get("Santi Score") or 0), float(x.get("CV Match") or 0), x.get("Posted Date", "")),
        reverse=True,
    )
    sponsor_news = fetch_recent_sponsor_news(fetch_text_fn=fetch_text) if fetch_visa_news else []

    return {
        "startups": merged_dir,
        "jobs": matched_jobs,
        "raw_jobs_scanned": len(dedup_raw),
        "hn_threads": hn_posts,
        "funding_news": funding_news,
        "sponsor_news": sponsor_news,
        "registry_stats": {"nl_ind_count": len(reg.get("nl_ind", set())), "uk_gov_count": len(reg.get("uk_gov", set()))},
        "warnings": warnings,
    }
