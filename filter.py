"""CLI filter for Akarshith's Startup Role Radar (Career Santi 1.0-5.0 rubric)."""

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
    layer: str = "",
    can_sponsor: bool = False,
    english_only: bool = False,
    min_santi: float = 3.5,
    max_team: int = 0,
    exclude_us_auth: bool = False,
) -> list[dict[str, Any]]:
    out = rows
    if min_santi > 0:
        out = [r for r in out if float(r.get("Santi Score") or 0) >= min_santi]
    if keyword:
        q = keyword.strip().lower()
        out = [r for r in out if any(q in str(v).lower() for v in r.values())]
    if track:
        tr = track.strip().lower()
        out = [r for r in out if tr in str(r.get("Personal Track", "")).lower() or tr in str(r.get("Role/Title", "")).lower()]
    if geo:
        g = geo.strip().lower()
        out = [r for r in out if g in str(r.get("Geo Fit", "")).lower() or g in str(r.get("Location", "")).lower()]
    if layer:
        ly = layer.strip().lower()
        out = [r for r in out if ly in str(r.get("Company Layer", "")).lower()]
    if can_sponsor:
        out = [r for r in out if "yes" in str(r.get("Can Sponsor", "")).lower() or "likely" in str(r.get("Can Sponsor", "")).lower()]
    if english_only:
        out = [r for r in out if "no (english ok)" in str(r.get("Local Lang Needed", "")).lower()]
    if exclude_us_auth:
        out = [
            r
            for r in out
            if str(r.get("Geo Scope", "")) not in ("US Work Auth Only", "Non-Target Region")
            and str(r.get("Geo Fit", "")) not in ("US Auth Required", "US / Non-Target Region", "Other / US Location")
        ]
    if max_team > 0:
        out = [r for r in out if str(r.get("Team Size", "")).isdigit() and int(r["Team Size"]) <= max_team]
    return sorted(out, key=lambda r: (float(r.get("Santi Score") or 0), float(r.get("CV Match") or 0)), reverse=True)


def main() -> int:
    p = argparse.ArgumentParser(description="Filter Career-Santi qualified startup roles.")
    p.add_argument("-k", "--keyword", default="", help="Keyword across company/title/skills")
    p.add_argument("--track", default="", help="Track e.g. Founder, BizOps, Solutions, Product, Data, Climate")
    p.add_argument("--geo", default="", help="Geo filter e.g. Europe, Spain, Germany, India, Worldwide")
    p.add_argument("--layer", default="", help="Company Layer: Startup or Sponsor")
    p.add_argument("--can-sponsor", action="store_true", help="Only roles where company can sponsor / is verified sponsor")
    p.add_argument("--english-only", action="store_true", help="Only roles where local language is not needed")
    p.add_argument("--min-santi", type=float, default=3.5, help="Minimum Career Santi score (1.0-5.0)")
    p.add_argument("--max-team", type=int, default=0, help="Max team size (e.g. 30)")
    p.add_argument("--no-us-auth", action="store_true", help="Exclude US Work Auth / Non-target regions")
    p.add_argument("--limit", type=int, default=25)
    p.add_argument("--json", action="store_true")
    args = p.parse_args()

    res = filter_jobs(
        load_jobs(),
        keyword=args.keyword,
        track=args.track,
        geo=args.geo,
        layer=args.layer,
        can_sponsor=args.can_sponsor,
        english_only=args.english_only,
        min_santi=args.min_santi,
        max_team=args.max_team,
        exclude_us_auth=args.no_us_auth,
    )[: args.limit]
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0
    print(f"Found {len(res)} Career-Santi qualified startup roles:")
    for r in res:
        print(
            f"- [{r.get('Santi Score', 0)}/5 ({r.get('Verdict', '')}) | {r['Company']} | Team {r['Team Size']}] "
            f"{r['Role/Title']} ({r.get('Geo Fit', '')} • CV {r.get('CV Match')}/5, NS {r.get('North Star')}/5) -> {r['Application Link']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
