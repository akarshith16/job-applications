"""Personalized startup role classifier, experience gate, and scoring engine for Akarshith Reddy."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

PROFILE_PATH = Path(__file__).resolve().parent / "profile.json"

_SENIOR_TITLE_RE = re.compile(
    r"\b(senior|sr\.?|staff|principal|distinguished|director|vp|vice\s+president|"
    r"head\s+of|chief\s+(?!of\s+staff)|partner|architect|tech\s+lead|team\s+lead|"
    r"engineering\s+manager|general\s+manager|group\s+product|executive\s+director)\b",
    re.I,
)
_LEAD_TITLE_RE = re.compile(r"\blead\b", re.I)
_EARLY_TITLE_RE = re.compile(
    r"\b(intern|internship|graduate|grad|junior|jr\.?|associate|analyst|entry|"
    r"trainee|early[\s-]career|working\s+student|werkstudent|pr[aá]cticas|becario|"
    r"founder'?s\s+associate|chief\s+of\s+staff|entrepreneur\s+in\s+residence|eir|fellow)\b",
    re.I,
)

# Roles outside Akarshith's engineering+MiM+analytics+ops+solutions background
_IRRELEVANT_TITLE_RE = re.compile(
    r"\b(account\s+executive|enterprise\s+ae|mid-market\s+ae|outbound\s+sdr|bdr|"
    r"sales\s+development\s+rep|recruiter|talent\s+acquisition|people\s+partner|hr\s|"
    r"human\s+resources|legal\s+counsel|general\s+counsel|attorney|paralegal|"
    r"controller|tax\s|payroll|bookkeeper|executive\s+assistant|office\s+manager|"
    r"graphic\s+designer|brand\s+designer|visual\s+designer|motion\s+designer|"
    r"founding\s+designer|ui/ux|ux\s+designer|product\s+designer|copywriter|video\s+editor|social\s+media\s+manager|"
    r"software\s+engineer(?:ing)?|kernel\s+engineer|compiler\s+engineer|cuda|gpu\s+engineer|rust\s+engineer|"
    r"ios\s+engineer|android\s+engineer|mobile\s+engineer|frontend\s+engineer|"
    r"front-end\s+engineer|backend\s+engineer|back-end\s+engineer|full[\s-]?stack\s+engineer|"
    r"devops|site\s+reliability|sre|security\s+engineer|cryptography|blockchain\s+engineer|"
    r"nurse|physician|clinician|therapist|pharmacist|chemist|biologist|wet\s+lab|"
    r"cell\s+line|molecular\s+biology|associate\s+scientist|research\s+scientist|"
    r"warehouse\s+associate|delivery\s+driver|customer\s+support\s+agent)\b",
    re.I,
)

_FOREIGN_LANG_REQ_RE = re.compile(
    r"(\b(?:german|french|dutch|italian|portuguese|japanese|korean|mandarin|arabic|swedish|danish|norwegian|finnish|polish)"
    r"(?:/(?:german|french|dutch|italian|portuguese|japanese|korean))*\s*(?:speaking|speaker|fluent|native|required)\b|"
    r"\((?:[^)]*\b(?:german|french|dutch|japanese|japan|dach)\b[^)]*)\))",
    re.I,
)

_SOLUTIONS_EXCEPTION_RE = re.compile(
    r"\b(solutions?\s+(?:engineer|consultant|architect|specialist)|forward\s+deployed|"
    r"implementation|pre-?sales|sales\s+engineer|customer\s+engineer|"
    r"ai\s+(?:automation|solutions|deployment|operations)|gtm\s+engineer)\b",
    re.I,
)

_YEARS_PATTERNS = [
    re.compile(
        r"(?:minimum|min\.?|at\s+least|require[ds]?|with)?\s*(\d{1,2})\s*(?:\+|to|-|–)?\s*(\d{1,2})?\s*\+?\s*"
        r"years?\s+(?:of\s+)?(?:relevant\s+|professional\s+|industry\s+|work\s+|hands-on\s+)?experience",
        re.I,
    ),
    re.compile(
        r"experience\s*(?::|of)?\s*(\d{1,2})\s*(?:\+|to|-|–)?\s*(\d{1,2})?\s*\+?\s*years?",
        re.I,
    ),
]

_TAG_RULES: list[tuple[str, list[str], int]] = [
    ("ai", ["ai ", "ai/", "llm", "generative ai", "agentic", "prompt", "automation", "genai", "machine learning"], 8),
    ("solutions", ["solutions", "forward deployed", "pre-sales", "presales", "demo", "client-facing", "implementation", "crm", "customer onboarding"], 8),
    ("data", ["sql", "python", "data analy", "tableau", "power bi", "looker", "reporting", "pipeline", "etl", "excel"], 7),
    ("analytics", ["analytics", "kpi", "metrics", "regression", "forecasting", "experimentation", "a/b test", "bi "], 6),
    ("dashboard", ["dashboard", "visualization", "reporting", "stakeholder"], 5),
    ("ops", ["operations", "process optimization", "workflow", "lean", "root cause", "sop", "cross-functional", "execution"], 7),
    ("supply_chain", ["supply chain", "logistics", "inventory", "procurement", "manufacturing", "production", "fulfillment"], 8),
    ("strategy", ["strategy", "market sizing", "tam", "competitive", "benchmarking", "c-suite", "strategic", "roadmap"], 7),
    ("gtm", ["go-to-market", "gtm", "pricing", "commercialization", "launch", "growth", "pitch"], 6),
    ("commercial", ["commercial", "roi", "revenue", "proposal", "business case", "unit economics", "margin"], 7),
    ("product", ["product management", "product manager", "agile", "scrum", "jira", "mvp", "backlog", "discovery", "saas"], 7),
    ("climate", ["climate", "carbon", "sustainability", "decarbonization", "esg", "net zero", "circular", "biochar"], 9),
    ("ev", ["ev ", "electric vehicle", "mobility", "battery", "automotive", "fleet"], 8),
    ("energy", ["energy", "clean tech", "cleantech", "renewable", "solar", "grid", "power"], 7),
    ("finance", ["financial model", "dcf", "valuation", "three-statement", "fp&a", "unit economics"], 6),
    ("manufacturing", ["manufacturing", "hardware", "mechanical", "cad", "industrial", "factory"], 7),
    ("growth", ["marketing mix", "attribution", "paid search", "acquisition", "funnel", "conversion"], 5),
]

_EUROPE_TARGET_RE = re.compile(
    r"\b(spain|madrid|barcelona|netherlands|amsterdam|rotterdam|utrecht|germany|berlin|munich|frankfurt|hamburg|"
    r"ireland|dublin|cork)\b",
    re.I,
)
_EUROPE_GENERAL_RE = re.compile(
    r"\b(europe|emea|eu\b|uk\b|united kingdom|london|paris|france|zurich|switzerland|stockholm|sweden|"
    r"lisbon|portugal|milan|italy|belgium|brussels|austria|vienna|denmark|copenhagen|cet|cest)\b",
    re.I,
)
_INDIA_RE = re.compile(
    r"\b(india|bengaluru|bangalore|mumbai|delhi|ncr|gurgaon|gurugram|hyderabad|pune|chennai|kochi|cochin)\b",
    re.I,
)


def load_profile(path: Path = PROFILE_PATH) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def classify_personal_track(title: str, desc_plain: str = "") -> str:
    t = (title or "").lower()
    if any(
        k in t
        for k in (
            "founder's associate",
            "founders associate",
            "founder associate",
            "chief of staff",
            "entrepreneur in residence",
            "eir",
            "ceo office",
            "founder's office",
            "founders office",
            "special projects",
        )
    ):
        return "Founder's Assoc & CoS"
    if _SOLUTIONS_EXCEPTION_RE.search(t):
        return "Solutions & Deployment"
    if any(
        k in t
        for k in (
            "business operations",
            "bizops",
            "biz ops",
            "commercial operations",
            "commercial analyst",
            "revenue operations",
            "revops",
            "strategy & operations",
            "strategy and operations",
            "operations associate",
            "operations analyst",
            "operations specialist",
            "operations coordinator",
            "operations manager",
            "supply chain",
            "logistics",
            "procurement",
            "digital transformation",
            "business analyst",
            "project manager",
            "program manager",
            "strategy analyst",
            "strategy associate",
        )
    ):
        return "BizOps, Strategy & Ops"
    if any(
        k in t
        for k in (
            "product manager",
            "associate product",
            "product analyst",
            "product operations",
            "product ops",
            "ai product",
            "prompt engineer",
            "ai operations",
            "workflow engineer",
        )
    ):
        return "Product & AI Ops"
    if any(
        k in t
        for k in (
            "data analyst",
            "business intelligence",
            "bi analyst",
            "analytics",
            "growth analyst",
            "growth associate",
            "gtm operations",
            "marketing analyst",
            "pricing analyst",
            "financial analyst",
            "venture analyst",
            "investment analyst",
            "research analyst",
        )
    ):
        return "Data, Growth & Analytics"
    if any(
        k in t
        for k in (
            "sustainability",
            "climate",
            "carbon",
            "esg",
            "energy",
            "ev ",
            "mobility",
            "mechanical",
            "manufacturing",
            "industrial",
            "process engineer",
            "product development engineer",
        )
    ):
        return "Climate, EV & Industrial"
    if any(k in t for k in ("founding", "generalist", "operations", "strategy", "analyst", "associate", "intern", "graduate")):
        # Check description for strong signal
        d = (desc_plain or "").lower()
        if any(k in d for k in ("supply chain", "climate", "sustainability", "carbon")):
            return "Climate, EV & Industrial"
        if any(k in d for k in ("sql", "python", "tableau", "analytics", "dashboard")):
            return "Data, Growth & Analytics"
        return "BizOps, Strategy & Ops"
    return "Other / General"


def extract_min_years(desc_plain: str) -> int | None:
    found: list[int] = []
    for pat in _YEARS_PATTERNS:
        for m in pat.finditer(desc_plain or ""):
            try:
                y = int(m.group(1))
                if 0 <= y <= 15:
                    found.append(y)
            except (TypeError, ValueError):
                continue
    return min(found) if found else None


def assess_experience_fit(title: str, desc_plain: str = "", team_size: int = 0) -> tuple[str, int, bool]:
    """Return (experience_flag, score_delta, is_over_leveled)."""
    t = title or ""
    if _SENIOR_TITLE_RE.search(t):
        return "Senior / Over-Leveled", -45, True
    min_yrs = extract_min_years(desc_plain)
    if min_yrs is not None and min_yrs >= 4:
        return f"Requires {min_yrs}+ Yrs (Over-Leveled)", -40, True
    if _EARLY_TITLE_RE.search(t):
        return "Entry / 0–2 Yrs Match", 16, False
    if min_yrs is not None and min_yrs <= 2:
        return f"0–{max(2, min_yrs)} Yrs Match", 14, False
    if min_yrs == 3:
        if team_size and team_size <= 25:
            return "2–3 Yrs (Early Startup Fit)", 4, False
        return "2–3 Yrs (Stretch Fit)", 2, False
    if _LEAD_TITLE_RE.search(t):
        if team_size and team_size <= 20:
            return "Early Lead (Team ≤20)", -4, False
        return "Lead Role (Usually 4+ Yrs)", -25, True
    if any(k in (desc_plain or "").lower() for k in ("master", "mba", "mim", "graduate", "early career", "new grad")):
        return "Grad / MiM Friendly", 10, False
    return "Early-Career / Unspecified Yrs", 4, False


def classify_geo_fit(location: str, geo_scope: str, desc_plain: str = "") -> tuple[str, int]:
    text = f"{location or ''} {geo_scope or ''}"
    if geo_scope == "US Work Auth Only":
        return "US Auth Required", -25
    if _EUROPE_TARGET_RE.search(text):
        return "Europe Target (ES/NL/DE/IE)", 12
    if _EUROPE_GENERAL_RE.search(text) or geo_scope == "EMEA / Europe":
        return "Europe / UK / EMEA", 9
    if geo_scope == "Worldwide / Anywhere":
        return "Worldwide / Anywhere", 10
    if _INDIA_RE.search(text) or geo_scope == "India / APAC":
        return "India / APAC", 9
    if "remote" in text.lower() and not re.search(r"\b(us|usa|united states|canada|americas)\b", text.lower()):
        return "Remote (Check Region)", 5
    return "Other / US Location", -12


def evaluate_role_for_candidate(
    job: dict[str, Any],
    desc_plain: str = "",
    profile: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Score a startup role against Akarshith's CV, projects, experience level, and geo targets."""
    prof = profile or load_profile()
    title = str(job.get("Role/Title") or "")
    company = str(job.get("Company") or "")
    one_liner = str(job.get("One-Liner") or "")
    industry = str(job.get("Industry") or "")
    loc = str(job.get("Location") or "")
    geo_scope = str(job.get("Geo Scope") or "")
    tsize_raw = str(job.get("Team Size") or "")
    tsize = int(tsize_raw) if tsize_raw.isdigit() else 0

    combined = f"{title} {one_liner} {industry} {desc_plain}".lower()
    is_solutions = bool(_SOLUTIONS_EXCEPTION_RE.search(title))
    is_irrelevant_title = bool(_IRRELEVANT_TITLE_RE.search(title)) and not is_solutions
    requires_other_lang = bool(_FOREIGN_LANG_REQ_RE.search(title))

    personal_track = classify_personal_track(title, desc_plain)
    exp_flag, exp_delta, over_leveled = assess_experience_fit(title, desc_plain, tsize)
    geo_fit, geo_delta = classify_geo_fit(loc, geo_scope, desc_plain)

    # Track base points (0-42)
    track_points = {
        "Founder's Assoc & CoS": 42,
        "Solutions & Deployment": 40,
        "BizOps, Strategy & Ops": 40,
        "Product & AI Ops": 36,
        "Data, Growth & Analytics": 36,
        "Climate, EV & Industrial": 38,
        "Other / General": 10,
    }.get(personal_track, 10)

    # Tag & skill overlap (0-36)
    matched_tags: dict[str, int] = {}
    for tag, keywords, weight in _TAG_RULES:
        if any(kw in combined for kw in keywords):
            matched_tags[tag] = weight

    # Cap skill overlap contribution cleanly
    skill_pts = min(36, sum(matched_tags.values()))

    # Startup stage / lean team bonus (0-8)
    stage_pts = 0
    if 1 <= tsize <= 30:
        stage_pts = 8
    elif 31 <= tsize <= 100:
        stage_pts = 5
    elif tsize == 0:
        stage_pts = 3

    raw_score = track_points + skill_pts + exp_delta + geo_delta + stage_pts
    if is_irrelevant_title:
        raw_score -= 45
    if requires_other_lang:
        raw_score -= 38
    match_score = max(0, min(99, int(round(raw_score))))

    # Pick top 3 projects from Master CV matching the role's tags
    tag_set = set(matched_tags.keys())
    if personal_track == "Founder's Assoc & CoS":
        tag_set |= {"strategy", "gtm", "ops"}
    elif personal_track == "Solutions & Deployment":
        tag_set |= {"solutions", "ai", "crm", "data"}
    elif personal_track == "BizOps, Strategy & Ops":
        tag_set |= {"ops", "commercial", "strategy"}
    elif personal_track == "Product & AI Ops":
        tag_set |= {"product", "ai", "agile"}
    elif personal_track == "Data, Growth & Analytics":
        tag_set |= {"data", "analytics", "dashboard"}
    elif personal_track == "Climate, EV & Industrial":
        tag_set |= {"climate", "ev", "sustainability"}

    ranked_projects = sorted(
        prof.get("projects", []),
        key=lambda p: (sum(1 for tg in p.get("tags", []) if tg in tag_set), len(p.get("tags", []))),
        reverse=True,
    )
    top_projects = [p["name"] for p in ranked_projects[:3]]

    # Build human-readable match reasons
    reasons: list[str] = []
    if personal_track != "Other / General":
        reasons.append(personal_track)
    if exp_delta >= 10:
        reasons.append(exp_flag)
    elif over_leveled:
        reasons.append(exp_flag)
    if geo_delta >= 9:
        reasons.append(geo_fit)
    top_kws = [t.replace("_", " ").upper() if t in ("ai", "ev", "gtm") else t.replace("_", " ").title() for t in list(matched_tags.keys())[:4]]
    if top_kws:
        reasons.append("Skills: " + ", ".join(top_kws))

    is_matched = (
        not is_irrelevant_title
        and not over_leveled
        and not requires_other_lang
        and personal_track != "Other / General"
        and match_score >= 52
    )

    if is_irrelevant_title:
        exclude_reason = "Outside Background (Pure Eng/Sales/HR/Design)"
    elif over_leveled:
        exclude_reason = exp_flag
    elif requires_other_lang:
        exclude_reason = "Requires Non-Spoken Local Language"
    elif personal_track == "Other / General":
        exclude_reason = "Non-Target Track"
    elif match_score < 52:
        exclude_reason = "Low Overall Fit"
    else:
        exclude_reason = ""

    return {
        "Personal Track": personal_track,
        "Match Score": match_score,
        "Experience Fit": exp_flag,
        "Geo Fit": geo_fit,
        "Matched Skills": ", ".join(top_kws) if top_kws else "General Strategy / Ops",
        "Matched Projects": " | ".join(top_projects),
        "Match Reasons": " • ".join(reasons[:4]),
        "is_matched": is_matched,
        "exclude_reason": exclude_reason,
        "company_one_liner": one_liner,
    }
