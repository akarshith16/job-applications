"""CLI filter for Akarshith's Startup Role Radar."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

from updater import JOBS_CSV


def load_jobs(csv_path: Path = JOBS_CSV) -> list[dict[str, str]]:
    if not csv_path.exists():
        return []
    with csv_path.open("r", newline="", encoding="utf-8") as fh:
        return [dict(r) for r in csv.DictReader(fh)]


def filter_jobs(
    rows: list[dict[str, Any]],
    *,
    keyword: str = "",
    track: str = "",
    geo: str = "",
    min_score: int = 0,
    max_team: int = 0,
    exclude_us_auth: bool = False,
) -> list[dict[str, Any]]:
    out = rows
    if min_score > 0:
        out = [r for r in out if int(r.get("Match Score") or 0) >= min_score]
    if keyword:
        q = keyword.strip().lower()
        out = [r for r in out if any(q in str(v).lower() for v in r.values())]
    if track:
        tr = track.strip().lower()
        out = [r for r in out if tr in str(r.get("Personal Track", "")).lower() or tr in str(r.get("Role/Title", "")).lower()]
    if geo:
        g = geo.strip().lower()
        out = [r for r in out if g in str(r.get("Geo Fit", "")).lower() or g in str(r.get("Location", "")).lower()]
    if exclude_us_auth:
        out = [
            r
            for r in out
            if str(r.get("Geo Scope", "")) != "US Work Auth Only"
            and str(r.get("Geo Fit", "")) not in ("US Auth Required", "Other / US Location")
        ]
    if max_team > 0:
        out = [r for r in out if str(r.get("Team Size", "")).isdigit() and int(r["Team Size"]) <= max_team]
    return sorted(out, key=lambda r: int(r.get("Match Score") or 0), reverse=True)


def main() -> int:
    p = argparse.ArgumentParser(description="Filter experience-matched startup roles.")
    p.add_argument("-k", "--keyword", default="", help="Keyword across company/title/skills")
    p.add_argument("--track", default="", help="Track e.g. Founder, BizOps, Solutions, Product, Data, Climate")
    p.add_argument("--geo", default="", help="Geo filter e.g. Europe, Spain, Germany, India, Worldwide")
    p.add_argument("--min-score", type=int, default=65, help="Minimum Match Score (0-99)")
    p.add_argument("--max-team", type=int, default=0, help="Max team size (e.g. 30)")
    p.add_argument("--no-us-auth", action="store_true", help="Exclude US Work Auth Only roles")
    p.add_argument("--limit", type=int, default=25)
    p.add_argument("--json", action="store_true")
    args = p.parse_args()

    res = filter_jobs(
        load_jobs(),
        keyword=args.keyword,
        track=args.track,
        geo=args.geo,
        min_score=args.min_score,
        max_team=args.max_team,
        exclude_us_auth=args.no_us_auth,
    )[: args.limit]
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0
    print(f"Found {len(res)} experience-matched startup roles:")
    for r in res:
        print(
            f"- [{r.get('Match Score', 0)}% | {r['Company']} | Team {r['Team Size']}] "
            f"{r['Role/Title']} ({r.get('Geo Fit', '')} • {r.get('Experience Fit', '')}) -> {r['Application Link']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
