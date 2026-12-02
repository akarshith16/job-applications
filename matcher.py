"""Career Santi (career-ops) 5-dimension 1.0–5.0 scoring & CV matching engine for Akarshith Reddy."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

PROFILE_PATH = Path(__file__).resolve().parent / "profile.json"

# 0. Strict Full-Time Only Guardrail (NO Internships / Working Students / Co-ops)
_INTERNSHIP_RE = re.compile(
    r"\b(intern|internship|internships|working\s+student|werkstudent|"
    r"pr[aá]cticas|becario|stagiaire|stage|co-op|summer\s+analyst|winter\s+analyst)\b",
    re.I,
)

# 1. Seniority & Over-leveling checks
_SENIOR_TITLE_RE = re.compile(
    r"\b(senior|sr\.?|staff|principal|distinguished|director|vp|vice\s+president|"
    r"head\s+of|chief\s+(?!of\s+staff)|partner|architect(?!.*graduate)|tech\s+lead|team\s+lead|"
    r"engineering\s+manager|general\s+manager|group\s+product|executive\s+director|fellow)\b",
    re.I,
)
_LEAD_TITLE_RE = re.compile(r"\blead\b", re.I)
_EARLY_TITLE_RE = re.compile(
    r"\b(intern|internship|graduate|grad|junior|jr\.?|associate(?!\s+(?:commercial\s+counsel|legal|general\s+counsel|attorney|scientist))|"
    r"analyst|entry|trainee|early[\s-]career|working\s+student|werkstudent|pr[aá]cticas|becario|"
    r"founder'?s?\s+associate|founders?\s+office|chief\s+of\s+staff|entrepreneur\s+in\s+residence|eir|orbit|galaxy)\b",
    re.I,
)

# 2. Hard Domain / Function Blockers (outside Akarshith's Mech Eng + IE MiM + BizOps/Solutions/Analytics/Product profile)
_HARD_BLOCKER_TITLE_RE = re.compile(
    r"\b(counsel|attorney|paralegal|legal\s+(?:engineer|ops|operations|specialist|associate)|"
    r"compliance|grc\b|risk\s+and\s+compliance|aml\b|kyc\b|fincrime|financial\s+crime|fraud\s+investigator|complaints?\s+management|"
    r"credit\s+risk|audit\s+experience\s+required|customs\s+(?:associate|broker|specialist)|billing\s+operations|accounts\s+payable|payroll|"
    r"bookkeeper|tax\s+(?:manager|associate|analyst)|audit(?:or)?|controller|"
    r"recruiter|talent\s+acquisition|people\s+(?:partner|ops|operations)|hr\b|human\s+resources|"
    r"internal\s+communications|executive\s+assistant|office\s+manager|receptionist|"
    r"field\s+sales|door[\s-]to[\s-]door|outbound\s+sdr|bdr\b|sales\s+development\s+rep|"
    r"account\s+executive|enterprise\s+ae|mid-market\s+ae|sales\s+executive|enterprise\s+sales|territory\s+manager|sales\s+compensation|"
    r"graphic\s+designer|brand\s+designer|visual\s+designer|motion\s+designer|founding\s+designer|"
    r"ui/ux|ux\s+designer|product\s+designer|copywriter|video\s+editor|social\s+media|brand\s+&\s+communication|"
    r"software\s+engineer(?:ing)?|backend\s+(?:infra|engineer)|front[\s-]?end\s+engineer|full[\s-]?stack\s+engineer|"
    r"machine\s+learning\s+engineer|ml\s+engineer|research\s+scientist|associate\s+scientist|data\s+scientist|"
    r"postgres\s+deployment|orioledb\s+deployment|multigres\s+deployment|forward\s+deployed\s+engineer\s*-\s*(?:ml|software)|"
    r"kernel\s+engineer|compiler|cuda|gpu\s+engineer|rust\s+engineer|ios\s+engineer|android\s+engineer|"
    r"mobile\s+engineer|devops|site\s+reliability|sre\b|security\s+engineer|corporate\s+security|cryptography|blockchain\s+engineer|"
    r"defense\s+and|defence\s+and|nurse|physician|clinician|therapist|pharmacist|chemist|biologist|wet\s+lab|cell\s+line|"
    r"warehouse\s+associate|delivery\s+driver|customer\s+support\s+agent|it\s+&\s+compliance|it\s+support)\b",
    re.I,
)

# Roles allowed even if title contains "engineer" or "consultant"
_DOMAIN_OVERRIDE_BLOCKER_RE = re.compile(
    r"\b(audit\s+experience\s+required|defense|defence|security\s+clearance|cleared\s+engineer)\b",
    re.I,
)

_HYBRID_TECH_BIZ_TITLE_RE = re.compile(
    r"\b(solutions?\s+(?:engineer|consultant|specialist)|solution\s+consultant|"
    r"forward\s+deployed(?!.*(?:software\s+engineer|ml\b))|value\s+engineer|pre-?sales|sales\s+engineer|deployment\s+(?:associate|strategist)|"
    r"implementation\s+(?:consultant|manager|specialist)|"
    r"ai\s+(?:solutions|deployment|automation)|product\s+development\s+engineer|process\s+engineer|"
    r"digital\s+transformation\s+consultant|technology\s+consultant)\b",
    re.I,
)

# Low-strategic / administrative signals (from _profile.md: "flag if heavily administrative without strategic upside")
_ADMIN_NO_STRATEGY_RE = re.compile(
    r"\b(maternity\s+cover|data\s+entry|scheduling\s+coordinator|reception|back[\s-]office\s+clerk|"
    r"invoice\s+processing|call\s+center|telemarketer|cold\s+call)\b",
    re.I,
)

# Required foreign languages that Akarshith does not speak fluently
_FOREIGN_LANG_REQ_RE = re.compile(
    r"(\b(?:german|french|dutch|italian|portuguese|japanese|korean|mandarin|arabic|swedish|danish|norwegian|finnish|polish)"
    r"(?:/(?:german|french|dutch|italian|portuguese|japanese|korean))*\s*(?:speaking|speaker|fluent|native|required)\b|"
    r"\((?:[^)]*\b(?:german|french|dutch|italian|portuguese|japanese|japan|dach|lombardia|cdmx|apac|latam)\b[^)]*)\)|"
    r"\b(?:fluent|native|c1|c2)\s+(?:in\s+)?(?:german|french|dutch|italian|portuguese|japanese|korean|mandarin)\b|"
    r":in\b|\b(?:baustellen|marktpartner|sistemi\s+energetici|categorie\s+protette)\b|"
    r"(?:-\s*(?:dach|italy|france|sweden|germany\s*\(german\)|nordics)\b))",
    re.I,
)

_NON_ENGLISH_STOPWORDS: dict[str, tuple[str, re.Pattern[str]]] = {
    "German": ("German", re.compile(r"\b(und|für|mit|wir|deine|ihre|aufgaben|profil|erfahrung|kenntnisse|unser|ziel|suchen)\b", re.I)),
    "Italian": ("Italian", re.compile(r"\b(per|con|esperienza|ricerchiamo|siamo|vuole|costruire|nostro|requisiti|attività|competenze)\b", re.I)),
    "French": ("French", re.compile(r"\b(nous|avec|pour|vous|missions|profil|expérience|recherchons|équipe|compétences|entreprise)\b", re.I)),
    "Spanish": ("Spanish", re.compile(r"\b(para|con|experiencia|buscamos|requisitos|equipo|empresa|puesto|habilidades|conocimientos)\b", re.I)),
    "Dutch": ("Dutch", re.compile(r"\b(wij|voor|met|jouw|ervaring|zoeken|binnen|onze|werkzaamheden|vereisten)\b", re.I)),
}

_EXPLICIT_JD_LANG_REQ_RE = re.compile(
    r"\b(fluent|native|business\s+fluent|proficient|bilingual|c1|c2|verhandlungssicher|muttersprachlich|"
    r"courant|bilingue|imprescindible|nativo)\s+(?:in\s+|level\s+in\s+|knowledge\s+of\s+)?"
    r"(german|deutsch|french|français|spanish|español|castellano|dutch|nederlands|italian|italiano|portuguese|japanese|korean|mandarin)\b|"
    r"\b(german|deutsch|french|français|spanish|español|dutch|nederlands|italian|italiano)\s+(?:is\s+)?(?:required|mandatory|essential|fluent|native|a\s+must)\b",
    re.I,
)
_ENGLISH_ONLY_OK_RE = re.compile(
    r"\b(english\s+is\s+(?:our\s+)?(?:working|main|primary|company)\s+language|english[\s-]speaking\s+(?:environment|team|workplace)|"
    r"no\s+(?:german|dutch|french|spanish|local\s+language)\s+(?:required|needed)|"
    r"(?:german|dutch|french|spanish)\s+(?:is\s+)?(?:a\s+plus|nice\s+to\s+have|not\s+required|optional))\b",
    re.I,
)

_CLIENT_FACING_ROLE_RE = re.compile(
    r"\b(gtm|go[\s-]to[\s-]market|sales|solutions?\s+(?:engineer|consultant)|pre-?sales|forward\s+deployed|"
    r"deployment\s+strategist|implementation|customer|client|consulting|venture\s+development|partnerships|"
    r"account|market\s+expansion)\b",
    re.I,
)
_GLOBAL_SCOPE_ROLE_RE = re.compile(
    r"\b(emea|global|international|europe|uk|united\s+kingdom|english|mena|apac|remote)\b",
    re.I,
)


def assess_language_fit(
    title: str,
    desc_plain: str,
    location: str,
    geo_fit: str,
    personal_track: str,
) -> dict[str, Any]:
    """Decide whether a local language is necessary based on JD text, role function, and country."""
    title_loc = f"{title or ''} {location or ''}"
    plain = desc_plain or ""

    # 1. Explicit title / local-marker blocker
    if _FOREIGN_LANG_REQ_RE.search(title_loc):
        return {
            "Language Verdict": "Local Language Required (Title/Location)",
            "Local Lang Needed": "Yes (Blocked)",
            "Language Reason": "Title/location specifies non-spoken local language or region",
            "lang_blocked": True,
            "lang_score_delta": -1.5,
        }

    # 2. Check if the JD itself is written in German/Italian/French/Spanish/Dutch
    sample = plain[:2500]
    if sample:
        for lang_name, pat in _NON_ENGLISH_STOPWORDS.values():
            hits = pat.findall(sample)
            if len({h.lower() for h in hits}) >= 4:
                return {
                    "Language Verdict": f"{lang_name} Required (JD Written in {lang_name})",
                    "Local Lang Needed": "Yes (Blocked)",
                    "Language Reason": f"Job description is written in {lang_name}",
                    "lang_blocked": True,
                    "lang_score_delta": -1.6,
                }

    # 3. Explicit English-working-language confirmation in JD
    if _ENGLISH_ONLY_OK_RE.search(plain):
        return {
            "Language Verdict": "English Confirmed (Local Lang Not Needed)",
            "Local Lang Needed": "No (English OK)",
            "Language Reason": "JD confirms English working language / local language optional",
            "lang_blocked": False,
            "lang_score_delta": 0.15,
        }

    # 4. Explicit fluency requirement in JD text (including fluent/native Spanish since candidate has Basic Spanish)
    m_req = _EXPLICIT_JD_LANG_REQ_RE.search(plain)
    if m_req:
        lang_tok = (m_req.group(2) or m_req.group(3) or "Local language").title()
        return {
            "Language Verdict": f"{lang_tok} Fluency Required in JD",
            "Local Lang Needed": "Yes (Blocked)",
            "Language Reason": f"JD explicitly requires fluent/native {lang_tok}",
            "lang_blocked": True,
            "lang_score_delta": -1.5,
        }

    # 5. Role + Country Decision Matrix when JD is in English & silent on language
    loc_low = (location or "").lower()
    is_english_country = bool(
        re.search(r"\b(uk|united kingdom|london|ireland|dublin|cork|india|bengaluru|bangalore|mumbai|delhi|remote|anywhere|global)\b", loc_low)
        or geo_fit in ("India / APAC", "Worldwide / Anywhere")
    )
    if is_english_country and not re.search(r"\b(germany|berlin|munich|france|paris|spain|madrid|barcelona|italy|milan|netherlands|amsterdam)\b", loc_low):
        return {
            "Language Verdict": "English Only (Country + Role)",
            "Local Lang Needed": "No (English OK)",
            "Language Reason": "English-speaking market / global remote role",
            "lang_blocked": False,
            "lang_score_delta": 0.1,
        }

    # Check country bucket in Continental Europe
    country_lang = ""
    if re.search(r"\b(germany|berlin|munich|frankfurt|hamburg|austria|vienna|zurich)\b", loc_low):
        country_lang = "German"
    elif re.search(r"\b(spain|madrid|barcelona|valencia)\b", loc_low):
        country_lang = "Spanish"
    elif re.search(r"\b(france|paris|lyon)\b", loc_low):
        country_lang = "French"
    elif re.search(r"\b(italy|milan|rome)\b", loc_low):
        country_lang = "Italian"
    elif re.search(r"\b(netherlands|amsterdam|rotterdam|utrecht|sweden|stockholm|denmark|copenhagen)\b", loc_low):
        country_lang = "Dutch/Nordic"

    is_client_facing = bool(_CLIENT_FACING_ROLE_RE.search(title or "")) or personal_track == "Solutions & Deployment"
    is_global_scope = bool(_GLOBAL_SCOPE_ROLE_RE.search(title or ""))

    if country_lang in ("German", "Spanish", "French", "Italian"):
        if is_client_facing and not is_global_scope:
            return {
                "Language Verdict": f"{country_lang} Likely Needed (Client Role in {country_lang[:2].upper()})",
                "Local Lang Needed": "Likely Yes (Check JD)",
                "Language Reason": f"Client-facing / GTM role in {location or country_lang} typically expects local fluency",
                "lang_blocked": False,
                "lang_score_delta": -0.6,
            }
        return {
            "Language Verdict": "English Sufficient (Internal / EMEA Role)",
            "Local Lang Needed": "No (English OK)",
            "Language Reason": f"English-posted internal/EMEA/tech role in {location or country_lang}",
            "lang_blocked": False,
            "lang_score_delta": 0.05,
        }

    if country_lang == "Dutch/Nordic":
        if is_client_facing and not is_global_scope and re.search(r"\b(benelux|netherlands|nordics|dutch|swedish)\b", (title or "").lower()):
            return {
                "Language Verdict": "Local Lang Possible (Regional Market)",
                "Local Lang Needed": "Likely Yes (Check JD)",
                "Language Reason": f"Regional market-facing role in {location}",
                "lang_blocked": False,
                "lang_score_delta": -0.4,
            }
        return {
            "Language Verdict": "English Hub (NL/Nordics Tech)",
            "Local Lang Needed": "No (English OK)",
            "Language Reason": f"Tech/startup role in English-first hub ({location})",
            "lang_blocked": False,
            "lang_score_delta": 0.1,
        }

    return {
        "Language Verdict": "English Sufficient",
        "Local Lang Needed": "No (English OK)",
        "Language Reason": "English posting with no local language blocker detected",
        "lang_blocked": False,
        "lang_score_delta": 0.05,
    }


_YEARS_PATTERNS = [
    # e.g. "5+ years of product management experience", "3-7 years in Sales Operations", "4+ years building production software"
    re.compile(
        r"(?<!last\s)(?<!past\s)(?:minimum|min\.?|at\s+least|require[ds]?|with|have|bring)?\s*"
        r"(\d{1,2})\s*(?:\+|to|-|–)?\s*(\d{1,2})?\s*\+?\s*years?\s+"
        r"(?:of\s+)?(?:[a-z0-9/&,\-]+\s+){0,4}?(?:experience|building|developing|leading|managing|working|in\s+(?:sales|revops|revenue|product|operations|consulting|analytics|strategy|engineering|marketing|finance|growth|b2b|saas))",
        re.I,
    ),
    re.compile(
        r"(?:experience|background|track\s+record)\s*(?::|of)?\s*(\d{1,2})\s*(?:\+|to|-|–)?\s*(\d{1,2})?\s*\+?\s*years?",
        re.I,
    ),
]

_PRODUCTION_SWE_JD_RE = re.compile(
    r"\b(production\s+(?:software|code|systems)|years?\s+(?:of\s+)?software\s+engineering|distributed\s+systems|"
    r"react|typescript|golang|rust|c\+\+|kubernetes|system\s+design\s+interview|algorithms\s+and\s+data\s+structures|"
    r"audit\s+experience\s+required|ex-founder\s+or)\b",
    re.I,
)

# Requirement-to-CV Evidence Mapping (Career-Ops Block B)
_EVIDENCE_PILLARS: list[tuple[str, list[str], str]] = [
    (
        "AI & Workflow Automation",
        ["ai ", "ai/", "llm", "generative ai", "agentic", "automation", "workflow", "prompt", "crm"],
        "Built AstraZeneca AI Clinical Simulator + Veeva CRM escalation & automated 20+ client reporting pipelines at Xo Pack",
    ),
    (
        "Data Analytics & BI (SQL / Python / Excel / Tableau)",
        ["sql", "python", "tableau", "power bi", "looker", "excel", "data analy", "dashboard", "bi ", "reporting", "kpi"],
        "Analyzed 7,385 vehicle models (Vehicle CO2 Decision Tool), 52-wk MMM regressions (2.4x ROI), & automated 20+ client pipelines",
    ),
    (
        "Commercial Ops, ROI Modeling & GTM Strategy",
        ["commercial", "roi", "pricing", "go-to-market", "gtm", "market sizing", "benchmark", "pitch", "business case", "revenue"],
        "Built ROI models & proposals lifting Xo Pack pitch conversion by 15%; Gibbon GTM ($15B TAM, 155 surveys) & VAYU ($25B carbon, 32% margin)",
    ),
    (
        "Operations, Supply Chain & Process Optimization",
        ["operations", "supply chain", "process improvement", "process optimization", "lean", "root cause", "logistics", "inventory", "manufacturing"],
        "Lifted Indo-MIM on-time delivery 20% across 4 units (+12% efficiency, -8 defects); John Deere $1.2B inventory & 90%+ OTD study",
    ),
    (
        "Client-Facing Solutions, Pre-Sales & Discovery",
        ["solutions", "pre-sales", "presales", "demo", "client-facing", "stakeholder", "implementation", "forward deployed", "customer success", "consulting"],
        "Owned requirements & RCA across 5+ customers at Indo-MIM (+15% reliability); partnered with execs on client ROI proposals at Xo Pack",
    ),
    (
        "Product Discovery, Agile & Financial Modeling",
        ["product manager", "product management", "prd", "agile", "scrum", "jira", "roadmap", "mvp", "financial model", "dcf", "valuation"],
        "Led AI EdTech MVP in 2-week Jira sprints (100+ user surveys); built 3-statement/DCF models ($10B+ company & Oklo SMR)",
    ),
    (
        "Climate Tech, Sustainability & EV/Mobility",
        ["climate", "carbon", "sustainability", "decarbonization", "esg", "net zero", "ev ", "electric vehicle", "mobility", "energy", "circular"],
        "Carbon Credits MRV Platform (Supabase), VAYU Biochar GTM, Vardhan 15+ EV model benchmarking, & SEAP EU 2035 circular roadmap",
    ),
]

_TAG_KEYWORDS: dict[str, list[str]] = {
    "ai": ["ai ", "ai/", "llm", "generative ai", "agentic", "prompt", "automation"],
    "solutions": ["solutions", "forward deployed", "pre-sales", "presales", "demo", "client-facing", "implementation", "crm"],
    "data": ["sql", "python", "data analy", "tableau", "power bi", "looker", "reporting", "excel"],
    "analytics": ["analytics", "kpi", "metrics", "regression", "forecasting", "bi "],
    "dashboard": ["dashboard", "visualization", "reporting"],
    "ops": ["operations", "process optimization", "workflow", "lean", "root cause", "execution"],
    "supply_chain": ["supply chain", "logistics", "inventory", "procurement", "manufacturing", "production"],
    "strategy": ["strategy", "market sizing", "tam", "competitive", "benchmarking", "strategic", "roadmap"],
    "gtm": ["go-to-market", "gtm", "pricing", "commercialization", "growth", "pitch"],
    "commercial": ["commercial", "roi", "revenue", "proposal", "business case", "margin"],
    "product": ["product management", "product manager", "agile", "scrum", "jira", "mvp", "backlog", "discovery"],
    "climate": ["climate", "carbon", "sustainability", "decarbonization", "esg", "net zero", "circular"],
    "ev": ["ev ", "electric vehicle", "mobility", "battery", "automotive", "fleet"],
    "energy": ["energy", "clean tech", "cleantech", "renewable", "solar", "grid"],
    "finance": ["financial model", "dcf", "valuation", "three-statement", "fp&a"],
    "manufacturing": ["manufacturing", "hardware", "mechanical", "industrial", "factory"],
}

_EUROPE_TARGET_RE = re.compile(
    r"\b(spain|madrid|barcelona|netherlands|amsterdam|rotterdam|utrecht|germany|berlin|munich|frankfurt|"
    r"hamburg|ireland|dublin|cork)\b",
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
_NON_TARGET_GEO_RE = re.compile(
    r"\b(midwest|northeast|southeast|tola|west\s+coast|east\s+coast|us\s+only|united\s+states|usa|"
    r"remote\s+in\s+the\s+us|us\s*[-–/]\s*remote|remote\s+us|amer\b|north\s+america|north\s+carolina|charlotte|"
    r"mexico|cdmx|latam|brazil|s[aã]o\s+paulo|japan|tokyo|korea|seoul|australia|sydney|singapore|"
    r"dubai|uae|mena|middle\s+east|saudi|riyadh|"
    r"canada|toronto|vancouver|san\s+francisco|new\s+york|boston|austin|seattle|chicago|atlanta)\b",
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
    if _HYBRID_TECH_BIZ_TITLE_RE.search(t):
        return "Solutions & Deployment"
    if any(
        k in t
        for k in (
            "business operations",
            "bizops",
            "biz ops",
            "commercial operations",
            "commercial analyst",
            "commercial planning",
            "revenue operations",
            "revops",
            "strategy & operations",
            "strategy and operations",
            "operations associate",
            "operations analyst",
            "operations specialist",
            "operations manager",
            "supply chain",
            "logistics",
            "procurement",
            "digital transformation",
            "business analyst",
            "strategic program",
            "program manager",
            "project manager",
            "strategy analyst",
            "strategy associate",
            "growth operations",
            "gtm associate",
            "gtm intern",
            "founding gtm",
            "deal operations",
        )
    ):
        return "BizOps, Strategy & Ops"
    if any(
        k in t
        for k in (
            "associate product",
            "junior product",
            "product manager",
            "product analyst",
            "product operations",
            "product ops",
            "ai product",
            "ai operations",
            "prompt engineer",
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
            "marketing strategist",
            "pricing analyst",
            "financial analyst",
            "credit analyst",
            "venture analyst",
            "investment analyst",
            "research analyst",
            "quality analyst",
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
            "fleet",
            "mechanical",
            "manufacturing",
            "industrial",
            "process engineer",
            "product development engineer",
        )
    ):
        return "Climate, EV & Industrial"
    if any(k in t for k in ("transformation", "consulting", "strategy", "operations", "gtm")):
        d = (desc_plain or "").lower()
        if any(k in d for k in ("climate", "sustainability", "carbon", "supply chain")):
            return "Climate, EV & Industrial"
        return "BizOps, Strategy & Ops"
    return "Other / General"


def extract_min_years(desc_plain: str) -> int | None:
    found: list[int] = []
    for pat in _YEARS_PATTERNS:
        for m in pat.finditer(desc_plain or ""):
            try:
                y = int(m.group(1))
                if 0 <= y <= 12:
                    found.append(y)
            except (TypeError, ValueError):
                continue
    return max(found) if found else None


def assess_experience_fit(title: str, desc_plain: str = "", team_size: int = 0) -> tuple[str, float, bool]:
    """Return (experience_flag, score_multiplier_or_cap, is_over_leveled)."""
    t = title or ""
    if _SENIOR_TITLE_RE.search(t):
        return "Senior / Over-Leveled", 1.8, True
    min_yrs = extract_min_years(desc_plain)
    if min_yrs is not None and min_yrs >= 4:
        return f"Requires {min_yrs}+ Yrs (Over-Leveled)", 2.0, True
    is_manager_pm = bool(re.search(r"\b(product\s+manager|program\s+manager|operations\s+manager|implementation\s+manager|sales\s+manager|revenue\s+operations\s+manager)\b", t, re.I))
    has_junior_qualifier = bool(re.search(r"\b(junior|associate|graduate|grad|entry|trainee|i\b|1\b)\b", t, re.I))
    if is_manager_pm and not has_junior_qualifier and (min_yrs is None or min_yrs >= 3):
        return "Manager/PM (Usually 4+ Yrs without Junior/0–2 Yrs Proof)", 2.2, True
    if _EARLY_TITLE_RE.search(t):
        return "Entry / 0–2 Yrs Match", 4.8, False
    if min_yrs is not None and min_yrs <= 2:
        return f"0–{max(2, min_yrs)} Yrs Match", 4.7, False
    if min_yrs == 3:
        if team_size and team_size <= 25:
            return "2–3 Yrs (Early Startup Stretch)", 3.8, False
        return "2–3 Yrs (Stretch Fit)", 3.5, False
    if _LEAD_TITLE_RE.search(t):
        if team_size and team_size <= 15:
            return "Early Lead (Team ≤15)", 3.4, False
        return "Lead Role (Usually 4+ Yrs)", 2.1, True
    if any(k in (desc_plain or "").lower() for k in ("master", "mba", "mim", "graduate", "early career", "new grad")):
        return "Grad / MiM Friendly", 4.4, False
    return "Early-Career / Unspecified Yrs", 3.7, False


def classify_geo_fit(location: str, geo_scope: str, title: str = "") -> tuple[str, float, bool]:
    """Return (geo_label, culture_geo_base, is_geo_blocked)."""
    text = f"{location or ''} {title or ''} {geo_scope or ''}"
    if geo_scope == "US Work Auth Only":
        return "US Auth Required", 1.4, True
    if _EUROPE_TARGET_RE.search(text):
        return "Europe Target (ES/NL/DE/IE)", 4.9, False
    if _EUROPE_GENERAL_RE.search(text) or geo_scope == "EMEA / Europe":
        return "Europe / UK / EMEA", 4.5, False
    if _INDIA_RE.search(text) or geo_scope == "India / APAC":
        return "India / APAC", 4.4, False
    if _NON_TARGET_GEO_RE.search(text):
        return "US / Non-Target Region", 1.6, True
    if geo_scope == "Worldwide / Anywhere":
        return "Worldwide / Anywhere", 4.6, False
    if "remote" in (location or "").lower():
        return "Remote (Check Region)", 3.6, False
    return "Other / US Location", 1.8, True


def _parse_salary_k(comp_text: str) -> int:
    m = re.search(r"(\d+)\s*k", comp_text or "", re.I)
    return int(m.group(1)) if m else 0


def evaluate_role_for_candidate(
    job: dict[str, Any],
    desc_plain: str = "",
    profile: dict[str, Any] | None = None,
    visa_info: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Evaluate a role using Career Santi (career-ops) 5-dimension 1.0-5.0 rubric + Full-Time & Visa guardrails."""
    prof = profile or load_profile()
    title = str(job.get("Role/Title") or "")
    one_liner = str(job.get("One-Liner") or "")
    industry = str(job.get("Industry") or "")
    loc = str(job.get("Location") or "")
    geo_scope = str(job.get("Geo Scope") or "")
    comp_text = str(job.get("Salary / Equity") or "")
    company_layer = str(job.get("Company Layer") or "Startup")
    tsize_raw = str(job.get("Team Size") or "")
    tsize = int(tsize_raw) if tsize_raw.isdigit() else 0

    combined = f"{title} {one_liner} {industry} {desc_plain}".lower()
    is_internship = bool(_INTERNSHIP_RE.search(title))
    is_hybrid_biz_tech = bool(_HYBRID_TECH_BIZ_TITLE_RE.search(title))
    has_hard_blocker = (bool(_HARD_BLOCKER_TITLE_RE.search(title)) and not is_hybrid_biz_tech) or bool(_DOMAIN_OVERRIDE_BLOCKER_RE.search(title))
    is_admin_low_upside = bool(_ADMIN_NO_STRATEGY_RE.search(title))

    personal_track = classify_personal_track(title, desc_plain)
    if personal_track in ("Solutions & Deployment", "Product & AI Ops") and _PRODUCTION_SWE_JD_RE.search(desc_plain or ""):
        has_hard_blocker = True
    exp_flag, exp_score, over_leveled = assess_experience_fit(title, desc_plain, tsize)
    geo_fit, geo_base, geo_blocked = classify_geo_fit(loc, geo_scope, title)
    lang_info = assess_language_fit(title, desc_plain, loc, geo_fit, personal_track)

    # --- Dimension 1: CV & Proof-Point Match (1.0 - 5.0) ---
    matched_evidence: list[str] = []
    matched_pillars: list[str] = []
    for pillar_name, keywords, cv_line in _EVIDENCE_PILLARS:
        hits = sum(1 for kw in keywords if kw in combined)
        if hits > 0:
            matched_pillars.append(pillar_name)
            matched_evidence.append(f"{pillar_name}: {cv_line}")

    pillar_cnt = len(matched_pillars)
    raw_cv = 2.0 + min(2.2, pillar_cnt * 0.48)
    if desc_plain and len(desc_plain) >= 200:
        # Bonus when full JD text actually substantiates multiple requirements
        if pillar_cnt >= 4:
            raw_cv += 0.45
        elif pillar_cnt <= 1:
            raw_cv -= 0.5
    else:
        # Thin/no JD text shouldn't get 5.0
        raw_cv = min(raw_cv, 3.8)

    # Blend experience level fit into CV match
    cv_match = min(raw_cv, exp_score) if over_leveled else (raw_cv * 0.65 + exp_score * 0.35)
    if has_hard_blocker:
        cv_match = min(cv_match, 1.8)
    cv_match = round(max(1.0, min(5.0, cv_match)), 2)

    # --- Dimension 2: North Star Alignment (1.0 - 5.0, from _profile.md) ---
    north_star_map = {
        "Founder's Assoc & CoS": 4.9,
        "BizOps, Strategy & Ops": 4.7,
        "Solutions & Deployment": 4.6,
        "Climate, EV & Industrial": 4.5,
        "Product & AI Ops": 4.4,
        "Data, Growth & Analytics": 4.0,
        "Other / General": 1.8,
    }
    north_star = north_star_map.get(personal_track, 1.8)
    if has_hard_blocker:
        north_star = min(north_star, 1.6)
    elif is_admin_low_upside:
        north_star = min(north_star, 2.3)
    # Extra check: pure SWE in description without business/product strategy
    if personal_track == "Solutions & Deployment" and "leetcode" in combined and not any(
        w in combined for w in ("client", "customer", "stakeholder", "roi", "demo", "pre-sales", "presales", "consulting")
    ):
        north_star -= 0.9
    north_star = round(max(1.0, min(5.0, north_star)), 2)

    # --- Dimension 3: Comp & Market (1.0 - 5.0) ---
    sal_k = _parse_salary_k(comp_text)
    if sal_k >= 75:
        comp_score = 4.6
    elif sal_k >= 45:
        comp_score = 4.1
    elif sal_k > 0:
        comp_score = 3.5
    elif "Equity" in comp_text:
        comp_score = 3.4
    else:
        comp_score = 3.1

    # --- Dimension 4: Cultural, Stage & Geo Signals (1.0 - 5.0) ---
    stage_bonus = 0.25 if (1 <= tsize <= 30) else (0.1 if 31 <= tsize <= 150 else 0.05)
    vinfo = visa_info or {}
    visa_delta = float(vinfo.get("visa_score_delta") or 0.0)
    culture_geo = round(max(1.0, min(5.0, geo_base + stage_bonus + max(-0.4, min(0.35, visa_delta)))), 2)

    # --- Dimension 5: Red Flags Penalty (0.0 down to -2.5) ---
    red_flags: list[str] = []
    penalty = 0.0
    if is_internship:
        red_flags.append("Internship / Working Student (Full-Time Only Guardrail)")
        penalty -= 2.0
    if vinfo.get("visa_blocked"):
        red_flags.append("No Visa Sponsorship stated in JD")
        penalty -= 1.6
    elif visa_delta <= -0.4:
        red_flags.append(str(vinfo.get("Visa Verdict") or "Sponsorship Risk"))
        penalty -= 0.5
    if has_hard_blocker:
        red_flags.append("Domain/Function mismatch (Legal/Compliance/Pure-SWE/Field-Sales/HR/Design)")
        penalty -= 1.5
    if over_leveled:
        red_flags.append(exp_flag)
        penalty -= 1.2
    if lang_info["lang_blocked"]:
        red_flags.append(lang_info["Language Verdict"])
        penalty -= 1.5
    elif lang_info["lang_score_delta"] < 0:
        red_flags.append(lang_info["Language Verdict"])
        penalty += float(lang_info["lang_score_delta"])
    if geo_blocked:
        red_flags.append(f"Geo/Work Auth barrier ({geo_fit})")
        penalty -= 1.1
    if is_admin_low_upside:
        red_flags.append("Administrative/temp cover with limited strategic upside")
        penalty -= 0.7

    weighted = (cv_match * 0.35) + (north_star * 0.25) + (comp_score * 0.15) + (culture_geo * 0.25)
    global_score = round(max(1.0, min(5.0, weighted + penalty)), 2)
    match_pct = int(round((global_score / 5.0) * 100))

    # Career-ops Verdict (exact thresholds from modes/_shared.md)
    if global_score >= 4.5:
        verdict = "Apply Immediately"
    elif global_score >= 4.0:
        verdict = "Good Match"
    elif global_score >= 3.5:
        verdict = "Stretch / Decent"
    else:
        verdict = "Skip (<3.5)"

    # Block B: Gaps & Mitigation
    gaps: list[str] = []
    if "2–3 Yrs" in exp_flag:
        gaps.append("Stretch years (2–3 yrs asked vs ~1.5 yrs): Mitigate by highlighting Indo-MIM full-time impact (+20% OTD) + IE Consulting/AI Lab delivery.")
    if personal_track == "Solutions & Deployment" and "python" in combined and "sql" in combined:
        gaps.append("Technical depth probe: Frame E-Form Vote, AstraZeneca AI Simulator & Xo Pack automated pipelines as production delivery.")
    if not gaps and pillar_cnt < 3:
        gaps.append("Limited JD overlap: Emphasize transferable analytical rigor and cross-functional speed.")

    # Block G: Posting Legitimacy (without live Playwright snapshot)
    legit_signals = 0
    if len(desc_plain) >= 350:
        legit_signals += 1
    if sal_k > 0 or "Equity" in comp_text:
        legit_signals += 1
    if any(k in combined for k in ("responsibilities", "requirements", "what you'll do", "about the role", "you will")):
        legit_signals += 1
    legitimacy = "High Confidence" if legit_signals >= 2 else "Proceed with Caution"

    # Pick top 3 CV Projects from profile.json
    matched_tags: set[str] = set()
    for tag, kws in _TAG_KEYWORDS.items():
        if any(kw in combined for kw in kws):
            matched_tags.add(tag)

    if personal_track == "Founder's Assoc & CoS":
        matched_tags |= {"strategy", "gtm", "ops"}
    elif personal_track == "Solutions & Deployment":
        matched_tags |= {"solutions", "ai", "crm", "data"}
    elif personal_track == "BizOps, Strategy & Ops":
        matched_tags |= {"ops", "commercial", "strategy"}
    elif personal_track == "Product & AI Ops":
        matched_tags |= {"product", "ai", "agile"}
    elif personal_track == "Data, Growth & Analytics":
        matched_tags |= {"data", "analytics", "dashboard"}
    elif personal_track == "Climate, EV & Industrial":
        matched_tags |= {"climate", "ev", "sustainability"}

    ranked_projects = sorted(
        prof.get("projects", []),
        key=lambda p: (sum(1 for tg in p.get("tags", []) if tg in matched_tags), len(p.get("tags", []))),
        reverse=True,
    )
    top_projects = [p["name"] for p in ranked_projects[:3]]

    # Only surface full-time, visa-viable, language-viable roles meeting Career Santi >= 3.50 without hard blockers
    is_matched = (
        not is_internship
        and not vinfo.get("visa_blocked")
        and not lang_info["lang_blocked"]
        and not has_hard_blocker
        and not over_leveled
        and not is_admin_low_upside
        and personal_track != "Other / General"
        and global_score >= 3.50
    )

    return {
        "Company Layer": company_layer,
        "Personal Track": personal_track,
        "Santi Score": global_score,
        "Match Score": match_pct,
        "Verdict": verdict,
        "CV Match": cv_match,
        "North Star": north_star,
        "Comp Score": comp_score,
        "Culture Geo": culture_geo,
        "Red Flags": "; ".join(red_flags) if red_flags else "None",
        "Legitimacy": legitimacy,
        "Experience Fit": exp_flag,
        "Geo Fit": geo_fit,
        "Language Verdict": lang_info["Language Verdict"],
        "Local Lang Needed": lang_info["Local Lang Needed"],
        "Language Reason": lang_info["Language Reason"],
        "Visa Verdict": str(vinfo.get("Visa Verdict") or "Unchecked"),
        "Can Sponsor": str(vinfo.get("Can Sponsor") or "Unchecked"),
        "Visa Evidence": str(vinfo.get("Visa Evidence") or ""),
        "Matched Skills": ", ".join(matched_pillars[:3]) if matched_pillars else personal_track,
        "Matched Evidence": " | ".join(matched_evidence[:4]),
        "Gaps Mitigation": " | ".join(gaps) if gaps else "No major gaps detected",
        "Matched Projects": " | ".join(top_projects),
        "Match Reasons": f"{global_score}/5 ({verdict}) • CV {cv_match} • NS {north_star} • {geo_fit}",
        "is_matched": is_matched,
        "exclude_reason": "; ".join(red_flags) if not is_matched else "",
        "company_one_liner": one_liner,
    }
