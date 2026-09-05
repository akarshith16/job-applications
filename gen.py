# -*- coding: utf-8 -*-
"""Generate tailored Typst CV + cover letter for a role, then compile to PDF."""
import json, os, re, subprocess, sys, unicodedata

BASE = r"C:\Users\akars\Desktop\ai-job-search-applications"
TYSTDIR = os.path.join(BASE, "typst")
GEN = os.path.join(BASE, "generated")
PDF = os.path.join(BASE, "pdf")
JOBS = r"C:\Users\akars\AppData\Local\Temp\opencode\jobs"
TYSTEXE = (r"C:\Users\akars\AppData\Local\Microsoft\WinGet\Packages"
           r"\Typst.Typst_Microsoft.Winget.Source_8wekyb3d8bbwe"
           r"\typst-x86_64-pc-windows-msvc\typst.exe")

PROFILE = {
    "name": "Akarshith Reddy",
    "contact": "Madrid, Spain | (+34) 627 944 952 | akarshith@student.ie.edu | LinkedIn",
    "city": "Madrid, Spain",
    "edu_ie": {
        "org": "IE BUSINESS SCHOOL",
        "loc": "MADRID, SPAIN",
        "degree": "Masters in Management (GPA \u2013 3.73/4)",
        "dates": "SEPT 2025 \u2013 EXPECTED DEC 2026",
        "bullets": [
            "Concentration in Digital Strategy and Transformation",
            "Events Officer at IE Net Impact Club, Member of IE Consulting Club",
            "Coursework: Operations & Supply Chain Management, Data Analytics, Digital Transformation, Strategy",
        ],
    },
    "edu_btech": {
        "org": "MS RAMAIAH INSTITUTE OF TECHNOLOGY",
        "loc": "BENGALURU, INDIA",
        "degree": "Bachelor of Engineering, Mechanical Engineering",
        "dates": "DEC 2020 \u2013 JUNE 2024",
        "bullets": ["Coursework: Operations Research, Product Design, Manufacturing Systems, Advanced Math"],
    },
    "exp_indo": {
        "org": "INDO - MIM",
        "loc": "BENGALURU, INDIA",
        "role": "Product Development Engineer",
        "dates": "SEPT 2024 \u2013 MAR 2025",
        "bullets": [
            "Improved service reliability by 15% by owning requirement clarification and issue resolution across 5+ customers using structured root-cause analysis (5-Why, RCA)",
            "Increased on-time delivery by 20% through daily workflow tracking across 4 production units using Agile/Kanban-style boards and Excel-based scheduling",
            "Enhanced process efficiency by 12% by applying Lean manufacturing principles to identify root causes and eliminate 8 recurring production defects",
        ],
    },
    "exp_vardhan": {
        "org": "VARDHAN CONSULTING ENGINEERS",
        "loc": "BENGALURU, INDIA",
        "role": "Research Intern",
        "dates": "JUL 2023 \u2013 AUG 2023",
        "bullets": [
            "Delivered EV design and sustainability insights by analyzing 15+ EV models, supporting early-stage planning decisions",
            "Informed C-suite positioning decisions by benchmarking 10+ competitors via structured market research and synthesizing trends",
            "Strengthened feasibility discussions by surfacing key technical and commercial risks across multiple EV design options",
        ],
    },
    "skills_technical": "Excel (advanced), PowerPoint, Python, SQL, AI & LLM Tools, Prompt Engineering, Data Analytics & Reporting",
    "skills_business": "Project & Stakeholder Management, Business Intelligence & Analytics, Digital Transformation, Business Analysis, Strategy & GTM",
    "languages": "English (Fluent); Hindi (Fluent); Kannada (Fluent); Telugu (Fluent); Spanish (basic)",
    "other": [
        "Volunteered for rural education initiatives, impacting 250+ students across 25 villages.",
        "Captained a 15-member town football team across 10+ district-level matches, achieving a finalist finish.",
        "Organized a tree plantation drive, managing logistics to plant 150 trees across 5 acres, boosting green cover by 10% and engaging 50+ community members.",
    ],
}


def load_jobs():
    with open(os.path.join(JOBS, "exp_check.json"), encoding="utf-8") as f:
        return json.load(f)


def jd_text(role_id):
    p = os.path.join(JOBS, "details", role_id + ".txt")
    if not os.path.exists(p):
        return ""
    with open(p, encoding="utf-8", errors="replace") as f:
        return f.read()


def norm(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return s.lower()


# Keyword -> relevance score for project/skill selection
ROLE_TAGMAP = {
    "observability": ["data", "analytics", "ai", "dashboard", "automation"],
    "monitoring": ["data", "analytics", "dashboard"],
    "cloud": ["data", "analytics", "ai"],
    "kubernetes": ["data", "ai"],
    "docker": ["data", "ai"],
    "pre-sales": ["data", "dashboard", "gtm"],
    "presales": ["data", "dashboard", "gtm"],
    "sales": ["gtm", "marketing", "strategy"],
    "solution": ["data", "analytics", "dashboard", "automation"],
    "ai": ["ai", "data", "automation", "analytics"],
    "artificial intelligence": ["ai", "data", "automation"],
    "llm": ["ai", "automation"],
    "data": ["data", "analytics", "dashboard", "modeling"],
    "analytics": ["data", "analytics", "dashboard", "modeling"],
    "dashboard": ["dashboard", "data", "automation"],
    "automation": ["automation", "data", "process"],
    "digital transformation": ["digital", "transformation", "strategy"],
    "transformation": ["transformation", "strategy"],
    "process improvement": ["ops", "process", "lean"],
    "six sigma": ["ops", "process", "lean"],
    "lean": ["ops", "process", "lean"],
    "supply chain": ["supply_chain", "ops", "logistics"],
    "operations": ["ops", "supply_chain"],
    "logistics": ["supply_chain", "ops"],
    "consulting": ["strategy", "gtm", "marketing"],
    "strategy": ["strategy", "gtm"],
    "sustainability": ["sustainability", "climate", "energy"],
    "energy": ["energy", "sustainability"],
    "climate": ["climate", "sustainability"],
    "finance": ["finance", "valuation", "modeling"],
    "valuation": ["finance", "valuation", "modeling"],
    "financial": ["finance", "valuation", "modeling"],
    "product": ["digital", "automation", "data"],
    "valuation": ["finance", "valuation"],
    "engineering": ["engineering", "ops", "manufacturing"],
    "manufacturing": ["manufacturing", "ops", "engineering"],
    "consultant": ["strategy", "gtm", "research"],
    "product manager": ["digital", "product", "data"],
    "project management": ["transformation", "ops", "digital"],
}


def detect_role_tags(jd):
    tags = set()
    low = norm(jd)
    for kw, tgs in ROLE_TAGMAP.items():
        if kw in low:
            tags.update(tgs)
    if not tags:
        tags = {"digital"}
    return tags


def craft_summary(role_tags, jd, role_title, company):
    # Build a punchy, non-aspirational summary tailored to the role
    tech_lean = bool(role_tags & {"data", "analytics", "ai", "dashboard", "automation", "modeling", "engineering"})
    business_exec = bool(role_tags & {"ops", "strategy", "gtm", "marketing", "transformation", "supply_chain", "process"})
    parts = []
    if tech_lean and business_exec:
        opener = ("Technical professional with a background in engineering, data analysis, and digital/AI "
                  "solutions, and hands-on experience translating business needs into working technical "
                  "solutions, demos, and dashboards.")
    elif tech_lean:
        opener = ("Analytical professional with an engineering background and hands-on experience in data "
                  "analysis, AI-assisted tools, and interactive dashboard development used to drive decisions.")
    else:
        opener = ("Results-oriented professional with a background in engineering, operations, and digital "
                  "transformation, experienced in turning business problems into structured, measurable outcomes.")
    parts.append(opener)
    parts.append("Skilled in communicating with both technical and business stakeholders and delivering measurable "
                 "results through structured analysis and hands-on execution.")
    return " ".join(parts)


def pick_projects(role_tags, jd, n=3):
    PROJECTS = [
        {"name": "E-Form Vote \u2013 Global Platform Engineer (Freelance)",
         "tags": ["digital", "ai", "data", "platform", "automation", "dashboards"],
         "desc": "Designed and shipped a 3D interactive voting platform with an integrated admin dashboard spanning 195 countries, implementing AI-assisted analytics for automated leadership reporting to replace manual aggregation."},
        {"name": "John Deere \u2013 Supply Chain & Operations Analysis",
         "tags": ["ops", "supply_chain", "data", "analytics", "manufacturing"],
         "desc": "Analyzed demand, capacity, and inventory across global operations handling 90k+ units, identifying a 38% demand decline and proposing actions reducing excess inventory by $1.2B and stabilizing 90%+ on-time delivery."},
        {"name": "Public Company Valuation & Financial Modeling",
         "tags": ["finance", "valuation", "modeling", "analytics"],
         "desc": "Built a three-statement financial model and DCF valuation for a $10B+ revenue company, analyzing key value drivers and sensitivity scenarios to assess intrinsic value."},
        {"name": "Oklo Inc. \u2013 Equity Research & Valuation (SMR / Clean Energy)",
         "tags": ["energy", "finance", "research", "sustainability"],
         "desc": "Conducted investment analysis and DCF-based valuation for a pre-revenue nuclear energy company, assessing risk, regulatory tailwinds, and AI-driven power demand upside."},
        {"name": "Gibbon Marketing \u2013 Strategy Evaluation & Validation",
         "tags": ["strategy", "marketing", "gtm", "research", "data"],
         "desc": "Evaluated two go-to-market strategies via market sizing (TAM $15bn, SAM $160m), validating the selection through 155 surveys and 10 interviews and confirming 58\u201366% price sensitivity."},
        {"name": "VAYU Carbon Removal \u2013 Climate Tech Strategy & Commercialization",
         "tags": ["sustainability", "climate", "gtm", "strategy", "energy"],
         "desc": "Developed a commercialization plan for a biochar carbon removal venture with 120+ farmers, analyzing a $25B market and validating a 32% net margin with a GTM strategy."},
        {"name": "Vehicle CO\u2082 Optimization \u2013 Data Analysis & Decision Tool",
         "tags": ["data", "analytics", "dashboard", "sustainability", "automation"],
         "desc": "Analyzed 7,385 vehicle models to identify key emission drivers and built an interactive dashboard to evaluate trade-offs, demonstrating up to 50% emission reduction."},
        {"name": "MediaMax Marketing Mix Modeling \u2013 ROI & Budget Optimization",
         "tags": ["data", "analytics", "marketing", "modeling", "dashboard"],
         "desc": "Developed regression-based models with adstock, lag, and seasonality to measure channel impact, quantified ROI differences, and recommended an optimized budget allocation."},
        {"name": "SEAP \u2013 Circular Transformation Strategy",
         "tags": ["sustainability", "transformation", "strategy", "energy", "ops"],
         "desc": "Designed a circular transformation roadmap for a wastewater company addressing the EU 2035 landfill ban, integrating renewable energy and sludge recovery to improve compliance and cost efficiency."},
        {"name": "Stier Racing Team \u2013 Brakes Lead & Sponsorship Manager",
         "tags": ["engineering", "leadership", "ops", "manufacturing"],
         "desc": "Led a 5-member team optimizing braking systems and raised $6,000 in sponsorships, achieving a 20% cost reduction through resource and vendor management."},
        {"name": "Banana Cluster \u2013 Supply Chain Design",
         "tags": ["supply_chain", "ops", "sustainability", "strategy"],
         "desc": "Structured an end-to-end supply chain for a banana fiber venture, evaluating sourcing, processing, and distribution models across South India with cost structures and logistics flows."},
    ]
    def score(p):
        return sum(1 for t in role_tags if t in p["tags"])
    ranked = sorted(PROJECTS, key=lambda p: (-score(p), p["name"]))
    chosen = [p for p in ranked if score(p) > 0][:n]
    for p in ranked:
        if p not in chosen and len(chosen) < n:
            chosen.append(p)
    return chosen[:n]


def craft_cover(role, jd, role_tags, projects):
    company = role["company"]
    loc = role["location"]
    title = role["title"]
    tech_lean = bool(role_tags & {"data", "analytics", "ai", "dashboard", "automation", "modeling"})
    # P1: why this company/role
    p1 = ("What draws me to the {t} role at {c} is the opportunity to combine technical depth with "
          "customer-facing solution design, helping organizations turn challenges into measurable outcomes. "
          "Having built my career from engineering into data and digital transformation, I work best where "
          "technical capability and business value meet, and I am well suited to supporting sales through "
          "demos, tailored solutions, and clear communication.").format(t=title, c=company if company else "your company")
    # P2: relevant past experience
    p2 = ("In my technical roles I have owned requirements, resolved complex issues, and built solutions that "
          "stakeholders depend on. As a Product Development Engineer I improved service reliability by 15% across "
          "5+ customers and increased on-time delivery by 20%, and I have since shipped data-driven platforms and "
          "dashboards that replace manual reporting. These experiences taught me to translate customer needs into "
          "working solutions and to communicate clearly with both technical and business audiences.")
    # P3: what excites
    p3 = ("What excites me about this role is its breadth - supporting the sales team, running demonstrations, "
          "designing tailored solutions, and driving continuous improvement. My hands-on work with data analysis, "
          "interactive dashboards, and AI-assisted tools has prepared me to craft demos that show real value, and I "
          "am comfortable moving between engineering detail and business-level conversations.")
    # P4: what I'd bring
    p4 = ("I would bring {c} strong ownership, a structured approach to problem solving, and genuine enthusiasm for "
          "technology that improves how organizations operate. I am confident I can contribute meaningfully to the "
          "team and to helping clients reach their goals.").format(c=company if company else "your team")
    return [p1, p2, p3, p4]


def esc(s):
    # For content placed inside Typst double-quoted STRING literals
    # (function arguments): only backslash and double-quote must be escaped.
    return s.replace("\\", "\\\\").replace('"', '\\"')


def md(s):
    # For content placed in raw Typst MARKUP (inside [...] blocks): escape the
    # markup/metadata-special characters so they render literally.
    return (s.replace("\\", "\\\\")
             .replace("$", "\\$")
             .replace("#", "\\#")
             .replace("[", "\\[")
             .replace("]", "\\]")
             .replace("*", "\\*")
             .replace("_", "\\_"))


def cv_typ(role, summary, projects):
    L = []
    L.append('#import "cv-lib.typ": *\n')
    L.append("#doc[")
    L.append('#namesection("%s", "%s")' % (PROFILE["name"], esc(PROFILE["contact"])))
    L.append('')
    L.append('#cvsection("Professional Summary")\n')
    L.append(md(summary))
    L.append('')
    L.append('#cvsection("Education")')
    for key in ("edu_ie", "edu_btech"):
        e = PROFILE[key]
        L.append('#orgline("%s", "%s")' % (e["org"], e["loc"]))
        L.append('#roleline("%s", "%s")' % (esc(e["degree"]), e["dates"]))
        L.append("#cvbullets[")
        for b in e["bullets"]:
            L.append("  + %s" % md(b))
        L.append("]")
    L.append('')
    L.append('#cvsection("Professional Experience")')
    for key in ("exp_indo", "exp_vardhan"):
        e = PROFILE[key]
        L.append('#orgline("%s", "%s")' % (e["org"], e["loc"]))
        L.append('#roleline("%s", "%s")' % (esc(e["role"]), e["dates"]))
        L.append("#cvbullets[")
        for b in e["bullets"]:
            L.append("  + %s" % md(b))
        L.append("]")
    L.append('')
    L.append('#cvsection("Skills & Languages")')
    L.append("#cvbullets[")
    L.append("  + *Technical:* %s" % md(PROFILE["skills_technical"]))
    L.append("  + *Business:* %s" % md(PROFILE["skills_business"]))
    L.append("  + *Languages:* %s" % md(PROFILE["languages"]))
    L.append("]")
    L.append('')
    L.append('#cvsection("Major Projects")')
    L.append("#cvbullets[")
    for p in projects:
        L.append('  + *%s:* %s' % (md(p["name"]), md(p["desc"])))
    L.append("]")
    L.append('')
    L.append('#cvsection("Leadership & Community Initiatives")')
    L.append("#cvbullets[")
    for o in PROFILE["other"]:
        L.append("  + %s" % md(o))
    L.append("]")
    L.append("]")
    return "\n".join(L)


def cover_typ(role, paras, date_str):
    L = []
    L.append('#import "cl-lib.typ": *\n')
    L.append("#doc[")
    L.append('#letterhead("%s")' % PROFILE["name"])
    L.append('#contactline("%s")' % esc(PROFILE["contact"]))
    L.append('#letterdate("%s")' % date_str)
    L.append('#recipient("%s", "%s")' % (esc(role["company"] if role["company"] else "Hiring Team"),
                                         esc(role["location"] if role["location"] else "")))
    L.append('#salutation("Dear Hiring Team,")')
    for para in paras:
        L.append("")
        L.append(md(para))
    L.append('#closing("%s", "%s")' % (PROFILE["name"], "Madrid, Spain"))
    L.append("]")
    return "\n".join(L)


def typ_escape_lib(s):
    return s.replace("\\", "\\\\")


def build(role, date_str="September 1, 2026"):
    jd = jd_text(role["id"])
    role_tags = detect_role_tags(jd)
    projects = pick_projects(role_tags, jd, 3)
    summary = craft_summary(role_tags, jd, role["title"], role["company"])
    cover = craft_cover(role, jd, role_tags, projects)

    os.makedirs(GEN, exist_ok=True)
    os.makedirs(PDF, exist_ok=True)
    safe = re.sub(r'[^A-Za-z0-9]+', '_', (role["company"] or "role")).strip("_").lower()
    outname = "%s_%s" % (safe, role["id"])
    cvname = outname + "_cv.typ"
    clname = outname + "_cover.typ"

    cvp = os.path.join(TYSTDIR, cvname)
    clp = os.path.join(TYSTDIR, clname)
    with open(cvp, "w", encoding="utf-8") as f:
        f.write(cv_typ(role, summary, projects))
    with open(clp, "w", encoding="utf-8") as f:
        f.write(cover_typ(role, cover, date_str))

    res = {}
    for tag, typf, pdfn in (("cv", cvname, outname + "_cv"), ("cover", clname, outname + "_cover")):
        typ_path = os.path.join(TYSTDIR, typf)
        pdf_path = os.path.join(PDF, pdfn + ".pdf")
        p = subprocess.run([TYSTEXE, "compile", typ_path, pdf_path],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        res[tag] = {"ok": p.returncode == 0, "pdf": pdf_path, "err": p.stdout or p.stderr}
    return {"outname": outname, "projects": [p["name"] for p in projects],
            "tags": sorted(role_tags), "summary": summary, "results": res}


if __name__ == "__main__":
    jobs = load_jobs()
    target = sys.argv[1] if len(sys.argv) > 1 else "4460198918"
    role = next((j for j in jobs if j["id"] == target), None)
    if not role:
        raise SystemExit("role not found: %s" % target)
    print(json.dumps(build(role), indent=2))
