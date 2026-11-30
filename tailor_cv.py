"""Generate a tailored Typst CV, Cover Letter, and Founder Cold-Outreach pitch for any matched startup role."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any

from matcher import load_profile
from updater import JSON_PATH

ROOT = Path(__file__).resolve().parent
TYPST_DIR = ROOT / "typst"
GEN_DIR = ROOT / "generated"
DEFAULT_TYPST_BIN = Path(
    r"C:\Users\akars\AppData\Local\Microsoft\WinGet\Packages\Typst.Typst_Microsoft.Winget.Source_8wekyb3d8bbwe\typst-x86_64-pc-windows-msvc\typst.exe"
)


def _esc(s: str) -> str:
    return (s or "").replace("\\", "\\\\").replace('"', '\\"')


def _md(s: str) -> str:
    return (
        (s or "")
        .replace("\\", "\\\\")
        .replace("$", "\\$")
        .replace("#", "\\#")
        .replace("[", "\\[")
        .replace("]", "\\]")
        .replace("*", "\\*")
        .replace("_", "\\_")
    )


def pick_projects_for_role(role: dict[str, Any], profile: dict[str, Any], n: int = 3) -> list[dict[str, Any]]:
    matched_names = [p.strip() for p in str(role.get("Matched Projects") or "").split("|") if p.strip()]
    by_name = {p["name"]: p for p in profile.get("projects", [])}
    chosen = [by_name[name] for name in matched_names if name in by_name]
    for p in profile.get("projects", []):
        if p not in chosen and len(chosen) < n:
            chosen.append(p)
    return chosen[:n]


def craft_summary(role: dict[str, Any]) -> str:
    track = str(role.get("Personal Track") or "")
    if "Solutions" in track:
        return (
            "Analytical Master in Management (IE Business School) candidate and Mechanical Engineer bridging technical "
            "product execution with client-facing solution design. Proven track record automating reporting pipelines across "
            "20+ clients, building ROI models that lifted pitch conversion by 15%, and shipping AI-driven workflow tools."
        )
    if "Product" in track:
        return (
            "Execution-focused Master in Management (IE Business School) candidate and Mechanical Engineer with hands-on "
            "product discovery, Agile/Scrum delivery, and AI workflow automation experience. Shipped B2B/EdTech MVPs, "
            "clinical AI simulators, and automated reporting systems delivering measurable conversion and efficiency gains."
        )
    if "Data" in track:
        return (
            "Quantitative Master in Management (IE Business School) candidate and Mechanical Engineer skilled in Python, SQL, "
            "Excel, Tableau, and AI automation. Experienced in automating multi-client reporting pipelines, regression-based ROI "
            "modeling, and building decision dashboards across commercial, mobility, and climate datasets."
        )
    if "Climate" in track:
        return (
            "Mechanical Engineer and Master in Management (IE Business School) candidate specializing in Digital Strategy, "
            "supply chain operations, and climate commercialization. Experienced across EV benchmarking, carbon MRV platforms, "
            "and industrial process optimization delivering +20% on-time delivery and +12% efficiency."
        )
    return (
        "Analytical and execution-focused Mechanical Engineer and Master in Management candidate at IE Business School "
        "(Digital Strategy & Transformation). Combines commercial operations, ROI modeling (+15% conversion), and process "
        "optimization (+20% on-time delivery) with hands-on AI/data automation to scale early-stage startup initiatives."
    )


def craft_cover_paragraphs(role: dict[str, Any], projects: list[dict[str, Any]]) -> list[str]:
    company = str(role.get("Company") or "your team")
    title = str(role.get("Role/Title") or "this role")
    one_liner = str(role.get("company_one_liner") or role.get("One-Liner") or "").strip()
    about_clause = f", particularly your focus on {one_liner.lower()}" if one_liner else ""
    proj_names = ", ".join(p["name"].split("–")[0].strip() for p in projects[:2])

    return [
        (
            f"I am excited to apply for the {title} role at {company}. What draws me to {company}{about_clause} "
            f"is the opportunity to operate at the intersection of structured execution, data/AI tooling, and commercial impact "
            f"in a fast-moving startup environment."
        ),
        (
            "Most recently, as Commercial Operations & Solutions Intern at Xo Pack, I automated reporting pipelines across 20+ "
            "clients, streamlined AP reconciliation across 30+ accounts with 100% accuracy, and built interactive ROI models with "
            "leadership that lifted pitch conversion by 15%. Previously, as a Product Development Engineer at Indo-MIM, I improved "
            "on-time delivery by 20% across 4 production units and eliminated 8 recurring defects through root-cause analysis."
        ),
        (
            f"Alongside my Master in Management in Digital Strategy & Transformation at IE Business School (GPA 3.73/4), I have "
            f"delivered hands-on initiatives including {proj_names}. These projects sharpened my ability to translate ambiguous "
            f"business and technical problems into working prototypes, clear stakeholder narratives, and measurable ROI."
        ),
        (
            f"I would bring {company} high ownership, comfort across both quantitative analysis and client/founder conversations, "
            "and a bias for shipping practical solutions quickly. Thank you for your time and consideration."
        ),
    ]


def craft_cold_outreach(role: dict[str, Any], projects: list[dict[str, Any]]) -> str:
    company = str(role.get("Company") or "Team")
    title = str(role.get("Role/Title") or "Role")
    batch = str(role.get("Batch / Round") or "recent round")
    one_liner = str(role.get("company_one_liner") or role.get("One-Liner") or "").strip()
    hook = f' — especially "{one_liner}"' if one_liner else ""
    p0 = projects[0]["name"] if projects else "AstraZeneca Spain AI Clinical Simulator"
    return (
        f"Subject: Akarshith Reddy (IE MiM + Mech Eng) x {company} — {title}\n\n"
        f"Hi {company} team,\n\n"
        f"Following your {batch} momentum{hook}. I'm finishing my Master in Management (Digital Strategy & Transformation, 3.73 GPA) "
        f"at IE Business School in Madrid, building on a Mechanical Engineering degree and ~1.5 yrs across commercial ops, "
        f"solutions, and manufacturing engineering.\n\n"
        f"Relevant proof of work:\n"
        f"- Automated 20+ client reporting pipelines & built ROI models at Xo Pack (+15% pitch conversion)\n"
        f"- Lifted on-time delivery 20% across 4 production units at Indo-MIM\n"
        f"- Shipped: {p0}\n\n"
        f"Happy to share a short 1-page teardown or jump on a 15-min chat this week.\n\n"
        f"Best,\nAkarshith Reddy\nakarshith@student.ie.edu"
    )


def render_cv_typ(profile: dict[str, Any], summary: str, projects: list[dict[str, Any]]) -> str:
    cand = profile["candidate"]
    lines = [
        '#import "../cv-lib.typ": *\n',
        "#doc[",
        f'#namesection("{_esc(cand["name"])}", "{_esc(cand["contact"])}")',
        "",
        '#cvsection("Professional Summary")\n',
        _md(summary),
        "",
        '#cvsection("Education")',
    ]
    for e in profile["education"]:
        lines.append(f'#orgline("{_esc(e["org"])}", "{_esc(e["loc"])}")')
        lines.append(f'#roleline("{_esc(e["degree"])}", "{_esc(e["dates"])}")')
        lines.append("#cvbullets[")
        for b in e["bullets"]:
            lines.append(f"  + {_md(b)}")
        lines.append("]")
    lines.extend(["", '#cvsection("Professional Experience")'])
    for e in profile["experience"]:
        lines.append(f'#orgline("{_esc(e["org"])}", "{_esc(e["loc"])}")')
        lines.append(f'#roleline("{_esc(e["role"])}", "{_esc(e["dates"])}")')
        lines.append("#cvbullets[")
        for b in e["bullets"]:
            lines.append(f"  + {_md(b)}")
        lines.append("]")
    lines.extend([
        "",
        '#cvsection("Skills & Languages")',
        "#cvbullets[",
        f'  + *Technical:* {_md(", ".join(profile["skills"]["technical"]))}',
        f'  + *Business:* {_md(", ".join(profile["skills"]["business"]))}',
        f'  + *Languages:* {_md("; ".join(cand["languages"]))}',
        "]",
        "",
        '#cvsection("Selected Projects")',
        "#cvbullets[",
    ])
    for p in projects:
        lines.append(f'  + *{_md(p["name"])}:* {_md(p["desc"])}')
    lines.extend(["]", "", '#cvsection("Leadership & Community Initiatives")', "#cvbullets["])
    for h in profile["other_highlights"]:
        lines.append(f"  + {_md(h)}")
    lines.extend(["]", "]"])
    return "\n".join(lines)


def render_cover_typ(profile: dict[str, Any], role: dict[str, Any], paras: list[str], date_str: str) -> str:
    cand = profile["candidate"]
    lines = [
        '#import "../cl-lib.typ": *\n',
        "#doc[",
        f'#letterhead("{_esc(cand["name"])}")',
        f'#contactline("{_esc(cand["contact"])}")',
        f'#letterdate("{_esc(date_str)}")',
        f'#recipient("{_esc(str(role.get("Company") or "Hiring Team"))}", "{_esc(str(role.get("Location") or ""))}")',
        '#salutation("Dear Hiring Team,")',
    ]
    for p in paras:
        lines.extend(["", _md(p)])
    lines.extend([f'#closing("{_esc(cand["name"])}", "{_esc(cand["location"])}")', "]"])
    return "\n".join(lines)


def _find_typst_bin() -> str | None:
    on_path = shutil.which("typst")
    if on_path:
        return on_path
    if DEFAULT_TYPST_BIN.exists():
        return str(DEFAULT_TYPST_BIN)
    return None


def generate_packet(role: dict[str, Any], *, out_dir: Path = GEN_DIR, compile_pdf: bool = True) -> dict[str, Any]:
    profile = load_profile()
    projects = pick_projects_for_role(role, profile, n=3)
    summary = craft_summary(role)
    paras = craft_cover_paragraphs(role, projects)
    outreach = craft_cold_outreach(role, projects)

    slug = re.sub(r"[^a-z0-9]+", "_", f"{role.get('Company', 'startup')}_{role.get('Role/Title', 'role')}".lower()).strip("_")[:60]
    typst_out = TYPST_DIR / "generated"
    typst_out.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    cv_typ_path = typst_out / f"{slug}_cv.typ"
    cl_typ_path = typst_out / f"{slug}_cover.typ"
    pitch_path = out_dir / f"{slug}_outreach.txt"

    date_str = datetime.now().strftime("%B %d, %Y")
    cv_typ_path.write_text(render_cv_typ(profile, summary, projects), encoding="utf-8")
    cl_typ_path.write_text(render_cover_typ(profile, role, paras, date_str), encoding="utf-8")
    pitch_path.write_text(outreach + "\n\n---\nCOVER LETTER:\n\n" + "\n\n".join(paras) + "\n", encoding="utf-8")

    compiled: dict[str, str] = {}
    typst_bin = _find_typst_bin() if compile_pdf else None
    if typst_bin:
        for tag, src in (("cv_pdf", cv_typ_path), ("cover_pdf", cl_typ_path)):
            pdf_out = out_dir / f"{slug}_{tag.replace('_pdf', '')}.pdf"
            proc = subprocess.run([typst_bin, "compile", "--root", str(ROOT), str(src), str(pdf_out)], capture_output=True, text=True)
            if proc.returncode == 0:
                compiled[tag] = str(pdf_out)

    return {
        "slug": slug,
        "company": role.get("Company"),
        "role": role.get("Role/Title"),
        "projects": [p["name"] for p in projects],
        "cv_typ": str(cv_typ_path),
        "cover_typ": str(cl_typ_path),
        "outreach_txt": str(pitch_path),
        "compiled": compiled,
    }


def main() -> int:
    p = argparse.ArgumentParser(description="Generate tailored CV, cover letter, and founder pitch for a matched role.")
    p.add_argument("--company", default="", help="Company name substring to match in data/startups_hub.json")
    p.add_argument("--index", type=int, default=0, help="0-based index of matched role in startups_hub.json")
    p.add_argument("--no-pdf", action="store_true", help="Skip Typst PDF compilation")
    args = p.parse_args()

    hub = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    jobs = hub.get("jobs", [])
    if not jobs:
        raise SystemExit("No matched jobs in data/startups_hub.json. Run python updater.py first.")

    if args.company:
        q = args.company.strip().lower()
        role = next((j for j in jobs if q in str(j.get("Company", "")).lower()), None)
        if not role:
            raise SystemExit(f"No matched role found for company query: {args.company}")
    else:
        role = jobs[min(args.index, len(jobs) - 1)]

    res = generate_packet(role, compile_pdf=not args.no_pdf)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
