# Akarshith's Startup Role Radar

Personalized, auto-updating startup job radar built for **Akarshith Reddy** (B.E. Mechanical Engineering + Master in Management in Digital Strategy & Transformation at IE Business School, ~1.5 yrs experience).

Unlike generic job boards or raw scrapers, this radar scans **YC 2023–2027 startups**, **European & Global startup ATS boards (Ashby, Greenhouse, Lever)**, **HN Who Is Hiring**, and **Sifted / EU-Startups / TechFundingNews / Inc42 / TechCrunch RSS** every 6 hours — and **filters out senior/staff/unrelated roles**, keeping only roles that genuinely match your experience (`0–3 yrs`), tracks, and target regions.

---

## Live Snapshot

<!-- RADAR_STATS:START -->
- **Last Auto-Sync:** `2026-11-30T10:48:25Z`
- **Raw Startup Roles Scanned:** `3638` roles across `865` startups
- **Experience-Matched Roles (0–3 Yrs Fit):** `435` roles (**301** High-Fit ≥75% • **167** EU / India / Worldwide)
- **Matched Tracks:** BizOps, Strategy & Ops (`194`), Solutions & Deployment (`91`), Data, Growth & Analytics (`57`), Climate, EV & Industrial (`48`), Product & AI Ops (`39`), Founder's Assoc & CoS (`6`)
- **Geo Fit Breakdown:** Other / US Location (`256`), Worldwide / Anywhere (`52`), Europe / UK / EMEA (`50`), Europe Target (ES/NL/DE/IE) (`45`), India / APAC (`20`)
<!-- RADAR_STATS:END -->

---

## Target Profile & Matching Rules (`profile.json` + `matcher.py`)

- **Experience Gate:** Rejects `Senior / Staff / Principal / Director / VP / Head of` titles and JDs requiring `4+ years` of experience; boosts `Intern / Graduate / Junior / Associate / Founder's Associate / 0–2 yrs`.
- **Target Role Tracks:**
  1. **Founder's Assoc & CoS** (Founder's Associate, Chief of Staff, Strategy & Ops)
  2. **BizOps, Strategy & Ops** (Business/Commercial Ops, RevOps, Supply Chain, Project/Program Mgmt)
  3. **Solutions & Deployment** (Solutions Engineer/Consultant, Forward Deployed, Implementation, Pre-Sales)
  4. **Product & AI Ops** (Associate PM, Product Ops, AI Product / Workflow Automation)
  5. **Data, Growth & Analytics** (Data/BI Analyst, Growth/Marketing Analytics, Financial/Venture Analyst)
  6. **Climate, EV & Industrial** (Climate/Carbon/Sustainability, EV/Mobility, Manufacturing/Process)
- **Geo Priority:** Prioritizes **Spain, Netherlands, Germany, Ireland, UK/EMEA, India, and Worldwide Remote**, while tagging US-Work-Auth-Only roles so they don't clutter your default feed.
- **Auto Project Mapping:** Automatically picks your top 3 matching projects from your Master CV (e.g., *AstraZeneca Spain AI Clinical Simulator*, *Carbon Credits MRV Platform*, *VAYU Carbon Removal*, *John Deere Supply Chain*, *MediaMax MMM*) for every role.

---

## Quick Start

```bash
# 1. Sync live startup roles & rebuild portal JSON/CSV/RSS/README
python updater.py

# 2. Filter locally from CLI
python filter.py --min-score 75 --geo Europe --no-us-auth

# 3. Generate tailored Typst CV, Cover Letter & Founder Pitch for a matched role
python tailor_cv.py --company "Invopop"

# 4. Run unit tests
python -m unittest discover -s tests -v
```

---

## Top Matched Startup Roles (Auto-Updated)

<!-- RADAR_TABLE:START -->
| Score | Startup | Role | Track | Exp Fit | Geo / Location | Team | Apply |
|---:|---|---|---|---|---|---:|---|
| **99%** | **incident.io** | Founders Associate (Product) | `Founder's Assoc & CoS` | Entry / 0–2 Yrs Match | Europe / UK / EMEA (London) | 75 | [Apply](https://jobs.ashbyhq.com/incident/5f72d65f-e474-44b4-b9ee-36b24ac3e80d) |
| **99%** | **Celonis** | Applied Value Engineer - AI and Pre-Sales Consultant | `Solutions & Deployment` | Grad / MiM Friendly | Europe / UK / EMEA (London, United Kingdom) | 95 | [Apply](https://job-boards.greenhouse.io/celonis/jobs/8067893003?gh_jid=8067893003) |
| **99%** | **Celonis** | Associate AI and Data Consultant - Galaxy Graduate Program | `Climate, EV & Industrial` | Entry / 0–2 Yrs Match | Europe Target (ES/NL/DE/IE) (Munich, Germany) | 95 | [Apply](https://job-boards.greenhouse.io/celonis/jobs/8209081003?gh_jid=8209081003) |
| **99%** | **Celonis** | Associate (AI) Solution Consultant | `Solutions & Deployment` | Entry / 0–2 Yrs Match | India / APAC (Bangalore, India) | 95 | [Apply](https://job-boards.greenhouse.io/celonis/jobs/7784391003?gh_jid=7784391003) |
| **99%** | **Celonis** | Associate (AI) Solution Consultant - Orbit Program | `Solutions & Deployment` | Entry / 0–2 Yrs Match | Europe Target (ES/NL/DE/IE) (Madrid, Spain) | 95 | [Apply](https://job-boards.greenhouse.io/celonis/jobs/8199108003?gh_jid=8199108003) |
| **99%** | **Celonis** | Associate (AI) Solution Consultant - Orbit Program | `Solutions & Deployment` | Entry / 0–2 Yrs Match | Europe Target (ES/NL/DE/IE) (Munich, Germany) | 95 | [Apply](https://job-boards.greenhouse.io/celonis/jobs/8216843003?gh_jid=8216843003) |
| **99%** | **Celonis** | Associate Applied (AI) Value Engineer (APAC) - Orbit Program | `Climate, EV & Industrial` | Entry / 0–2 Yrs Match | Europe Target (ES/NL/DE/IE) (Madrid, Spain) | 95 | [Apply](https://job-boards.greenhouse.io/celonis/jobs/7995509003?gh_jid=7995509003) |
| **99%** | **Celonis** | Associate Deployment Engineer - Galaxy Graduate Program | `Climate, EV & Industrial` | Entry / 0–2 Yrs Match | Europe Target (ES/NL/DE/IE) (Munich, Germany) | 95 | [Apply](https://job-boards.greenhouse.io/celonis/jobs/7627719003?gh_jid=7627719003) |
| **99%** | **Celonis** | Associate Technology Consultant - Galaxy Graduate Program | `Climate, EV & Industrial` | Entry / 0–2 Yrs Match | Europe Target (ES/NL/DE/IE) (Munich, Germany) | 95 | [Apply](https://job-boards.greenhouse.io/celonis/jobs/8209080003?gh_jid=8209080003) |
| **99%** | **Celonis** | Associate Technology Consultant - Galaxy Graduate Program | `Climate, EV & Industrial` | Entry / 0–2 Yrs Match | India / APAC (Bangalore, India) | 95 | [Apply](https://job-boards.greenhouse.io/celonis/jobs/8203121003?gh_jid=8203121003) |
| **99%** | **Celonis** | Intern AI & Management Consulting (Value Engineering) | `Climate, EV & Industrial` | Entry / 0–2 Yrs Match | Europe / UK / EMEA (Paris, France) | 95 | [Apply](https://job-boards.greenhouse.io/celonis/jobs/7767090003?gh_jid=7767090003) |
| **99%** | **Celonis** | Intern AI Solutions & Value Engineering (Agentic Customer Journey) | `Solutions & Deployment` | Entry / 0–2 Yrs Match | Europe Target (ES/NL/DE/IE) (Madrid, Spain) | 95 | [Apply](https://job-boards.greenhouse.io/celonis/jobs/8213877003?gh_jid=8213877003) |
| **99%** | **Celonis** | Intern CCO Enablement & Programs | `Climate, EV & Industrial` | Entry / 0–2 Yrs Match | Europe Target (ES/NL/DE/IE) (Madrid, Spain) | 95 | [Apply](https://job-boards.greenhouse.io/celonis/jobs/8078124003?gh_jid=8078124003) |
| **99%** | **Celonis** | Intern Demo Experience & Applied AI | `Climate, EV & Industrial` | Entry / 0–2 Yrs Match | Europe Target (ES/NL/DE/IE) (Madrid, Spain) | 95 | [Apply](https://job-boards.greenhouse.io/celonis/jobs/8208057003?gh_jid=8208057003) |
| **99%** | **Celonis** | Intern Strategic Program Management | `Climate, EV & Industrial` | Entry / 0–2 Yrs Match | Europe Target (ES/NL/DE/IE) (Madrid, Spain) | 95 | [Apply](https://job-boards.greenhouse.io/celonis/jobs/8156996003?gh_jid=8156996003) |
| **99%** | **Celonis** | Intern Strategic Program Management | `Climate, EV & Industrial` | Entry / 0–2 Yrs Match | Europe Target (ES/NL/DE/IE) (Munich, Germany) | 95 | [Apply](https://job-boards.greenhouse.io/celonis/jobs/8156989003?gh_jid=8156989003) |
| **99%** | **Celonis** | Intern Technology & Management Consulting (Value Engineering) | `Climate, EV & Industrial` | Entry / 0–2 Yrs Match | Europe / UK / EMEA (Paris, France) | 95 | [Apply](https://job-boards.greenhouse.io/celonis/jobs/7962340003?gh_jid=7962340003) |
| **99%** | **Celonis** | Working Student Legal Operations and Technology | `Climate, EV & Industrial` | Entry / 0–2 Yrs Match | Europe Target (ES/NL/DE/IE) (Munich, Germany) | 95 | [Apply](https://job-boards.greenhouse.io/celonis/jobs/7813096003?gh_jid=7813096003) |
| **99%** | **Monzo** | Credit Analyst | `Data, Growth & Analytics` | Entry / 0–2 Yrs Match | Europe / UK / EMEA (London; Remote (UK)) | 95 | [Apply](https://job-boards.greenhouse.io/monzo/jobs/8098919) |
| **99%** | **Samsara** | Sales Engineer, Mid Market - Midwest | `Solutions & Deployment` | 0–2 Yrs Match | Worldwide / Anywhere (Remote - MI; Remote - MN; Remote - MO; Remote - OH; Remote - WI) | 95 | [Apply](https://www.samsara.com/company/careers/roles/8148303?gh_jid=8148303) |
| **99%** | **Samsara** | Sales Engineer, Mid Market - Northeast | `Solutions & Deployment` | 0–2 Yrs Match | Worldwide / Anywhere (Remote - MA; Remote - NJ; Remote - NY; Remote - PA) | 95 | [Apply](https://www.samsara.com/company/careers/roles/7848428?gh_jid=7848428) |
| **99%** | **Samsara** | Sales Engineer - Mid Market - Southeast | `Solutions & Deployment` | 0–2 Yrs Match | Worldwide / Anywhere (Remote - FL; Remote - GA; Remote - NC) | 95 | [Apply](https://www.samsara.com/company/careers/roles/8148274?gh_jid=8148274) |
| **99%** | **Samsara** | Sales Engineer, Mid Market - TOLA | `Solutions & Deployment` | 0–2 Yrs Match | Worldwide / Anywhere (Remote - OK; Remote - TX) | 95 | [Apply](https://www.samsara.com/company/careers/roles/7848459?gh_jid=7848459) |
| **99%** | **Samsara** | Sales Engineer - Mid Market - West | `Solutions & Deployment` | 0–2 Yrs Match | Worldwide / Anywhere (Remote - AZ; Remote - CO; Remote - NM; Remote - NV; Remote - OR; Remote - UT) | 95 | [Apply](https://www.samsara.com/company/careers/roles/8148328?gh_jid=8148328) |
| **99%** | **Vercel** | GRC Analyst | `BizOps, Strategy & Ops` | Entry / 0–2 Yrs Match | Europe / UK / EMEA (Hybrid - San Francisco, New York City, London) | 95 | [Apply](https://job-boards.greenhouse.io/vercel/jobs/6102654004) |
| **99%** | **Harvey** | Associate Commercial Counsel | `BizOps, Strategy & Ops` | Entry / 0–2 Yrs Match | Europe Target (ES/NL/DE/IE) (Munich) | 95 | [Apply](https://jobs.ashbyhq.com/harvey/95d7c087-8283-4e17-937d-2ee363ec95ef) |
| **99%** | **Wayflyer** | Graduate Credit Analyst | `Data, Growth & Analytics` | Entry / 0–2 Yrs Match | Worldwide / Anywhere (Charlotte, North Carolina) | 90 | [Apply](https://jobs.ashbyhq.com/wayflyer/39556af7-07f0-40ac-9d1b-ca141beace27) |
| **99%** | **SumUp** | Vendor Operations Performance Analyst | `Data, Growth & Analytics` | Entry / 0–2 Yrs Match | Europe Target (ES/NL/DE/IE) (Berlin, Germany) | 95 | [Apply](https://sumup.com/careers/positions/8543373002?gh_jid=8543373002) |
| **99%** | **N26** | Compliance and Prevention Associate (Complaints Management) | `BizOps, Strategy & Ops` | Entry / 0–2 Yrs Match | Europe Target (ES/NL/DE/IE) (Berlin) | 95 | [Apply](https://n26.com/en-eu/careers/positions/8161390?gh_jid=8161390) |
| **99%** | **N26** | Data Analyst - Investments | `Data, Growth & Analytics` | Entry / 0–2 Yrs Match | Europe Target (ES/NL/DE/IE) (Barcelona) | 95 | [Apply](https://n26.com/en-eu/careers/positions/8203962?gh_jid=8203962) |

*Showing top 30 of 435 experience-matched startup roles. Open `index.html` or [`Startup_Jobs.csv`](Startup_Jobs.csv) for all matches.*
<!-- RADAR_TABLE:END -->
