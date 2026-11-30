"""Master updater for Akarshith's Startup Role Radar: CSVs, JSON, RSS 2.0, Link Health & README."""

from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape as xml_escape

from link_checker import check_links_health
from sync_startups import sync_all_startups

REPO_ROOT = Path(__file__).resolve().parent
STARTUPS_CSV = REPO_ROOT / "Startups_Directory.csv"
JOBS_CSV = REPO_ROOT / "Startup_Jobs.csv"
JSON_PATH = REPO_ROOT / "data" / "startups_hub.json"
LINK_HEALTH_PATH = REPO_ROOT / "data" / "link_health.json"
RSS_PATH = REPO_ROOT / "assets" / "feed.xml"
SOURCES_PATH = REPO_ROOT / "sources.json"
README_PATH = REPO_ROOT / "README.md"

STARTUP_FIELDS = [
    "Company",
    "Batch / Round",
    "Stage",
    "VC Backers",
    "Team Size",
    "Size Tier",
    "Region",
    "Industry",
    "One-Liner",
    "ATS Source",
    "Matched Roles",
    "Website",
    "Career Link",
    "Source URL",
]

JOB_FIELDS = [
    "Company",
    "Role/Title",
    "Personal Track",
    "Match Score",
    "Experience Fit",
    "Geo Fit",
    "Stage",
    "Batch / Round",
    "VC Backers",
    "Team Size",
    "Size Tier",
    "Salary / Equity",
    "Work Mode",
    "Geo Scope",
    "Location",
    "Matched Skills",
    "Matched Projects",
    "Match Reasons",
    "Posted Date",
    "Application Link",
    "Source",
]

STATS_START = "<!-- RADAR_STATS:START -->"
STATS_END = "<!-- RADAR_STATS:END -->"
TABLE_START = "<!-- RADAR_TABLE:START -->"
TABLE_END = "<!-- RADAR_TABLE:END -->"


def load_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", newline="", encoding="utf-8") as fh:
        return [dict(r) for r in csv.DictReader(fh)]


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fieldnames})


def parse_min_salary_k(comp_text: str) -> int:
    m = re.search(r"(\d+)\s*k", comp_text or "", re.I)
    return int(m.group(1)) if m else 0


def generate_rss_feed(jobs: list[dict[str, Any]], rss_path: Path = RSS_PATH, *, max_items: int = 50) -> Path:
    now_rfc = datetime.now(timezone.utc).strftime("%a, %d %b %Y %H:%M:%S +0000")
    featured = sorted(
        jobs,
        key=lambda j: (int(j.get("Match Score") or 0), j.get("Posted Date", "")),
        reverse=True,
    )[:max_items]
    items_xml: list[str] = []
    for j in featured:
        title = xml_escape(f"[{j.get('Match Score', 0)}% Fit • {j['Company']}] {j['Role/Title']}")
        desc = xml_escape(
            f"Track: {j.get('Personal Track', '')} | Exp: {j.get('Experience Fit', '')} | "
            f"Geo: {j.get('Geo Fit', '')} ({j.get('Location', '')}) | Team: {j.get('Team Size', '')} | "
            f"Matched Projects: {j.get('Matched Projects', '')}"
        )
        guid = xml_escape(f"{j['Company']}::{j['Role/Title']}::{j['Application Link']}")
        items_xml.append(
            "    <item>\n"
            f"      <title>{title}</title>\n"
            f"      <link>{xml_escape(str(j['Application Link']))}</link>\n"
            f"      <guid isPermaLink=\"false\">{guid}</guid>\n"
            f"      <description>{desc}</description>\n"
            f"      <pubDate>{now_rfc}</pubDate>\n"
            "    </item>"
        )
    rss = (
        '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0">\n  <channel>\n'
        "    <title>Akarshith's Startup Role Radar — Experience-Matched Startup Roles</title>\n"
        "    <link>https://akarshith16.github.io/job-applications/</link>\n"
        "    <description>Auto-updated startup roles matched to B.E. Mechanical + IE MiM (BizOps, Solutions, Product, Analytics, Climate).</description>\n"
        f"    <lastBuildDate>{now_rfc}</lastBuildDate>\n"
        + "\n".join(items_xml)
        + "\n  </channel>\n</rss>\n"
    )
    rss_path.parent.mkdir(parents=True, exist_ok=True)
    rss_path.write_text(rss, encoding="utf-8")
    return rss_path


def _load_link_health(path: Path = LINK_HEALTH_PATH) -> dict[str, Any]:
    if not path.exists():
        return {"checked_at": "", "total_urls": 0, "summary": {}, "urls": {}}
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {"checked_at": "", "total_urls": 0, "summary": {}, "urls": {}}
    except json.JSONDecodeError:
        return {"checked_at": "", "total_urls": 0, "summary": {}, "urls": {}}


def _replace_block(text: str, start: str, end: str, body: str) -> str:
    pat = re.compile(rf"{re.escape(start)}.*?{re.escape(end)}", re.DOTALL)
    return pat.sub(f"{start}\n{body}\n{end}", text, count=1) if pat.search(text) else text


def _md(val: Any) -> str:
    return str(val or "").replace("|", "\\|").replace("\n", " ").strip()


def update_readme(
    startups: list[dict[str, Any]],
    jobs: list[dict[str, Any]],
    payload: dict[str, Any],
    readme_path: Path = README_PATH,
) -> None:
    if not readme_path.exists():
        return
    tracks = Counter(j.get("Personal Track", "") for j in jobs)
    geos = Counter(j.get("Geo Fit", "") for j in jobs)

    stats_md = (
        f"- **Last Auto-Sync:** `{payload['generated_at']}`\n"
        f"- **Raw Startup Roles Scanned:** `{payload['raw_jobs_scanned']}` roles across `{len(startups)}` startups\n"
        f"- **Experience-Matched Roles (0–3 Yrs Fit):** `{len(jobs)}` roles (**{payload['high_fit_count']}** High-Fit ≥75% • **{payload['eu_india_remote_count']}** EU / India / Worldwide)\n"
        f"- **Matched Tracks:** " + ", ".join(f"{k} (`{v}`)" for k, v in tracks.most_common()) + "\n"
        f"- **Geo Fit Breakdown:** " + ", ".join(f"{k} (`{v}`)" for k, v in geos.most_common(5))
    )

    lines = [
        "| Score | Startup | Role | Track | Exp Fit | Geo / Location | Team | Apply |",
        "|---:|---|---|---|---|---|---:|---|",
    ]
    for j in jobs[:30]:
        lines.append(
            f"| **{j.get('Match Score', 0)}%** | **{_md(j['Company'])}** | {_md(j['Role/Title'])} | "
            f"`{_md(j.get('Personal Track'))}` | {_md(j.get('Experience Fit'))} | {_md(j.get('Geo Fit'))} ({_md(j.get('Location'))}) | "
            f"{_md(j.get('Team Size'))} | [Apply]({j['Application Link']}) |"
        )
    if len(jobs) > 30:
        lines.append(f"\n*Showing top 30 of {len(jobs)} experience-matched startup roles. Open `index.html` or [`Startup_Jobs.csv`](Startup_Jobs.csv) for all matches.*")

    content = readme_path.read_text(encoding="utf-8")
    content = _replace_block(content, STATS_START, STATS_END, stats_md)
    content = _replace_block(content, TABLE_START, TABLE_END, "\n".join(lines))
    readme_path.write_text(content, encoding="utf-8")


def run_update(*, sync_network: bool = True, check_links: bool = False) -> dict[str, Any]:
    if sync_network:
        synced = sync_all_startups(SOURCES_PATH)
        startups = synced["startups"]
        jobs = synced["jobs"]
        raw_scanned = synced["raw_jobs_scanned"]
        hn_threads = synced["hn_threads"]
        funding_news = synced["funding_news"]
        warnings = synced["warnings"]
    else:
        startups = load_csv(STARTUPS_CSV)
        jobs = load_csv(JOBS_CSV)
        prev: dict[str, Any] = {}
        if JSON_PATH.exists():
            try:
                prev = json.loads(JSON_PATH.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                prev = {}
        raw_scanned = int(prev.get("raw_jobs_scanned") or len(jobs))
        hn_threads = prev.get("hn_threads", [])
        funding_news = prev.get("funding_news", [])
        warnings = []

    role_counts = Counter(str(j["Company"]).strip().lower() for j in jobs)
    for s in startups:
        s["Matched Roles"] = str(role_counts.get(str(s["Company"]).strip().lower(), 0))
    startups.sort(
        key=lambda s: (int(s.get("Matched Roles") or 0) > 0, int(s.get("Matched Roles") or 0), s.get("Company", "")),
        reverse=True,
    )

    probe_urls = [
        str(s.get("Career Link") or "")
        for s in startups
        if str(s.get("Career Link") or "").startswith(("http://", "https://"))
        and "ycombinator.com/companies/" not in str(s.get("Career Link") or "")
    ]
    lh = check_links_health(probe_urls, LINK_HEALTH_PATH) if check_links else _load_link_health()
    url_map = lh.get("urls") or {}
    for s in startups:
        s["link_status"] = (url_map.get(s.get("Career Link", "")) or {}).get("status", "unchecked")

    write_csv(STARTUPS_CSV, STARTUP_FIELDS, startups)
    write_csv(JOBS_CSV, JOB_FIELDS, jobs)

    enriched_jobs = [
        {
            **j,
            "Match Score": int(j.get("Match Score") or 0),
            "salary_min_k": parse_min_salary_k(str(j.get("Salary / Equity") or "")),
        }
        for j in jobs
    ]
    eu_india_remote = sum(
        1
        for j in enriched_jobs
        if str(j.get("Geo Fit") or "").startswith(("Europe", "Worldwide", "India"))
    )
    payload = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "as_of_date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "total_startups": len(startups),
        "raw_jobs_scanned": raw_scanned,
        "total_jobs": len(enriched_jobs),
        "high_fit_count": sum(1 for j in enriched_jobs if j["Match Score"] >= 75),
        "eu_india_remote_count": eu_india_remote,
        "early_team_jobs": sum(1 for j in enriched_jobs if "True Founding" in str(j.get("Size Tier", "")) or "Early Seed" in str(j.get("Size Tier", ""))),
        "disclosed_comp_count": sum(1 for j in enriched_jobs if j["salary_min_k"] > 0),
        "track_counts": dict(Counter(str(j.get("Personal Track", "")) for j in enriched_jobs)),
        "geo_fit_counts": dict(Counter(str(j.get("Geo Fit", "")) for j in enriched_jobs)),
        "size_tier_counts": dict(Counter(str(j.get("Size Tier", "")) for j in enriched_jobs)),
        "link_health": {"checked_at": lh.get("checked_at", ""), "total_urls": lh.get("total_urls", 0), "summary": lh.get("summary", {})},
        "startups": startups,
        "jobs": enriched_jobs,
        "hn_threads": hn_threads,
        "funding_news": funding_news,
    }
    JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    JSON_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    generate_rss_feed(enriched_jobs)
    update_readme(startups, enriched_jobs, payload)
    payload["warnings"] = warnings
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description="Update Akarshith's Startup Role Radar datasets and portal JSON.")
    parser.add_argument("--no-sync", action="store_true", help="Rebuild from CSVs without network API calls.")
    parser.add_argument("--check-links", action="store_true", help="Run HTTP link health verification.")
    args = parser.parse_args()
    res = run_update(sync_network=not args.no_sync, check_links=args.check_links)
    print(
        f"Scanned {res['raw_jobs_scanned']} raw roles -> {res['total_jobs']} matched roles across {res['total_startups']} startups "
        f"({res['high_fit_count']} High-Fit >=75%, {res['eu_india_remote_count']} EU/India/Worldwide) | Warnings: {len(res['warnings'])}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
