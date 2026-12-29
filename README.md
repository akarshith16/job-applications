# Akarshith's Startup Role Radar

Personalized, auto-updating startup job radar built for **Akarshith Reddy** (B.E. Mechanical Engineering + Master in Management in Digital Strategy & Transformation at IE Business School, ~1.5 yrs experience).

Unlike generic job boards or raw scrapers, this radar scans **YC 2023–2027 startups**, **European & Global startup ATS boards (Ashby, Greenhouse, Lever)**, **HN Who Is Hiring**, and **Sifted / EU-Startups / TechFundingNews / Inc42 / TechCrunch RSS** every 6 hours — and **filters out senior/staff/unrelated roles**, keeping only roles that genuinely match your experience (`0–3 yrs`), tracks, and target regions.

---

## Live Snapshot

<!-- RADAR_STATS:START -->
- **Last Auto-Sync:** `2026-12-29T20:52:33Z`
- **Raw Startup Roles Scanned:** `6807` roles across `898` startups
- **Career Santi Qualified Roles (≥3.5/5):** `109` roles (**20** Apply Immediately ≥4.5/5 • **85** Good Match ≥4.0/5 • **109** EU / India / Worldwide)
- **Matched Tracks:** Solutions & Deployment (`54`), BizOps, Strategy & Ops (`36`), Data, Growth & Analytics (`10`), Founder's Assoc & CoS (`4`), Climate, EV & Industrial (`4`), Product & AI Ops (`1`)
- **Geo Fit Breakdown:** Europe / UK / EMEA (`49`), Europe Target (ES/NL/DE/IE) (`37`), India / APAC (`21`), Worldwide / Anywhere (`2`)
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
| Santi Score | Verdict | Startup | Role | Track | Geo / Location | Team | Apply |
|---:|---|---|---|---|---|---:|---|
| **4.69/5** | `Apply Immediately` | **Modal Labs** | GTM Associate | BizOps, Strategy & Ops | Europe / UK / EMEA (London) | 45 | [Apply](https://jobs.ashbyhq.com/modal/c429f591-7a07-4c7a-b096-7c8b6b05d026) |
| **4.64/5** | `Apply Immediately` | **Attio** | Solutions Engineer [Pre and Post-Sales] - Mid-Market | Solutions & Deployment | Europe / UK / EMEA (London) | 65 | [Apply](https://jobs.ashbyhq.com/attio/eef50b66-c092-4018-bff5-08b81889a4f4) |
| **4.54/5** | `Apply Immediately` | **Notion** | Solutions Consultant, Mid-Market, Spain | Solutions & Deployment | Europe Target (ES/NL/DE/IE) (Dublin, Ireland) | 800 | [Apply](https://jobs.ashbyhq.com/notion/07ee080d-468c-4590-a82e-be806c3332d8) |
| **4.54/5** | `Apply Immediately` | **Notion** | Solutions Consultant, Mid Market, MEA | Solutions & Deployment | Europe Target (ES/NL/DE/IE) (Dublin, Ireland) | 800 | [Apply](https://jobs.ashbyhq.com/notion/499cda6b-522b-4596-8a4c-30efbb1e6b2a) |
| **4.54/5** | `Apply Immediately` | **Notion** | Solutions Consultant, Mid-Market, Benelux | Solutions & Deployment | Europe Target (ES/NL/DE/IE) (Dublin, Ireland) | 800 | [Apply](https://jobs.ashbyhq.com/notion/9392cc22-547f-4089-8677-54f0d80c77a6) |
| **4.54/5** | `Apply Immediately` | **Notion** | Solutions Consultant, Enterprise, Nordics | Solutions & Deployment | Europe Target (ES/NL/DE/IE) (Dublin, Ireland) | 800 | [Apply](https://jobs.ashbyhq.com/notion/3038ee95-ed44-49a5-9808-1382c4e6cfe9) |
| **4.54/5** | `Apply Immediately` | **Notion** | Solutions Consultant, Mid-Market, CEE | Solutions & Deployment | Europe Target (ES/NL/DE/IE) (Dublin, Ireland) | 800 | [Apply](https://jobs.ashbyhq.com/notion/d6298237-6607-4d2b-956b-1ca6b20a12c4) |
| **4.54/5** | `Apply Immediately` | **Notion** | Solutions Consultant, Enterprise, MEDIT | Solutions & Deployment | Europe Target (ES/NL/DE/IE) (Dublin, Ireland) | 800 | [Apply](https://jobs.ashbyhq.com/notion/8109628c-ff17-4e90-b388-d159dc1c53ca) |
| **4.54/5** | `Apply Immediately` | **Notion** | Solutions Consultant, Commercial, MEA | Solutions & Deployment | Europe Target (ES/NL/DE/IE) (Dublin, Ireland) | 800 | [Apply](https://jobs.ashbyhq.com/notion/10760f33-dd07-4343-ad30-3f26db7f8eee) |
| **4.54/5** | `Apply Immediately` | **Notion** | Solutions Consultant, Commercial, DACH | Solutions & Deployment | Europe Target (ES/NL/DE/IE) (Dublin, Ireland) | 800 | [Apply](https://jobs.ashbyhq.com/notion/6c53f83d-c1c2-4e62-bb4a-8532838409da) |
| **4.54/5** | `Apply Immediately` | **Notion** | Solutions Consultant, Mid-Market, UKI | Solutions & Deployment | Europe Target (ES/NL/DE/IE) (Dublin, Ireland) | 800 | [Apply](https://jobs.ashbyhq.com/notion/3b519524-cc8d-495d-a708-c57e78aca792) |
| **4.54/5** | `Apply Immediately` | **Notion** | Solutions Consultant, Commercial, Benelux | Solutions & Deployment | Europe Target (ES/NL/DE/IE) (Dublin, Ireland) | 800 | [Apply](https://jobs.ashbyhq.com/notion/7ee208b1-f87e-4627-9081-b2478327a02c) |
| **4.54/5** | `Apply Immediately` | **Notion** | Solutions Consultant, Mid-Market, Nordics | Solutions & Deployment | Europe Target (ES/NL/DE/IE) (Dublin, Ireland) | 800 | [Apply](https://jobs.ashbyhq.com/notion/3c031ac2-ef25-4335-8189-b021733275b3) |
| **4.54/5** | `Apply Immediately` | **Notion** | Solutions Consultant, Commercial,  Nordics | Solutions & Deployment | Europe Target (ES/NL/DE/IE) (Dublin, Ireland) | 800 | [Apply](https://jobs.ashbyhq.com/notion/ead1a249-985b-49b3-bfd1-cced30e985ed) |
| **4.54/5** | `Apply Immediately` | **Notion** | Solutions Consultant, Commercial, France | Solutions & Deployment | Europe Target (ES/NL/DE/IE) (Dublin, Ireland) | 800 | [Apply](https://jobs.ashbyhq.com/notion/f7ea6f19-fc0f-482c-b5a8-1271747fea1b) |
| **4.53/5** | `Apply Immediately` | **incident.io** | Solutions Engineer | Solutions & Deployment | Europe / UK / EMEA (London) | 75 | [Apply](https://jobs.ashbyhq.com/incident/e6cdd1c0-fd1f-4a5d-bf6d-a5fa22b1646e) |
| **4.53/5** | `Apply Immediately` | **Modal Labs** | Revenue Operations | BizOps, Strategy & Ops | Europe / UK / EMEA (London) | 45 | [Apply](https://jobs.ashbyhq.com/modal/21227978-6373-480f-a700-53cad135d8c4) |
| **4.53/5** | `Apply Immediately` | **Modal Labs** | Revenue Operations | BizOps, Strategy & Ops | Europe / UK / EMEA (Stockholm) | 45 | [Apply](https://jobs.ashbyhq.com/modal/071da781-5891-4db4-8a71-0e5f86f2b46f) |
| **4.52/5** | `Apply Immediately` | **Comena** | Founder's Associate | Founder's Assoc & CoS | Europe Target (ES/NL/DE/IE) (Munich) | 8 | [Apply](https://jobs.ashbyhq.com/comena/fcba4825-dc4f-431a-8831-c4bcd0cad7b6) |
| **4.5/5** | `Apply Immediately` | **Celonis** | Value Engineer | Solutions & Deployment | Europe Target (ES/NL/DE/IE) (Amsterdam, Netherlands) | 3000 | [Apply](https://job-boards.greenhouse.io/celonis/jobs/8218386003?gh_jid=8218386003) |
| **4.48/5** | `Good Match` | **Trigger.dev** | Founders Associate/EA | Founder's Assoc & CoS | Europe / UK / EMEA (London) | 12 | [Apply](https://jobs.ashbyhq.com/triggerdev/a5afec7e-057d-4205-93ae-7504b56e8727) |
| **4.48/5** | `Good Match` | **Flexport** | Global Operations Associate - Ocean Freight | BizOps, Strategy & Ops | Europe / UK / EMEA (København, Capital Region of Denmark, Denmark) | 2500 | [Apply](https://job-boards.greenhouse.io/flexport/jobs/8195554) |
| **4.47/5** | `Good Match` | **DataSnipper** | GTM Engineer | Climate, EV & Industrial | Europe Target (ES/NL/DE/IE) (Amsterdam) | 350 | [Apply](https://jobs.ashbyhq.com/datasnipper/5820263e-a066-4217-a0b2-6ce8eaad663d) |
| **4.45/5** | `Good Match` | **Celonis** | Associate (AI) Solution Consultant | Solutions & Deployment | India / APAC (Bangalore, India) | 3000 | [Apply](https://job-boards.greenhouse.io/celonis/jobs/7784391003?gh_jid=7784391003) |
| **4.45/5** | `Good Match` | **Alan** | Operations Expert | BizOps, Strategy & Ops | Europe Target (ES/NL/DE/IE) (Madrid, Spain; Barcelona, Spain) | 600 | [Apply](https://jobs.ashbyhq.com/alan/647ba040-b2bf-444b-b64d-5c01f6390e64) |
| **4.45/5** | `Good Match` | **Notion** | Solutions Consultant, Mid Market, UKI | Solutions & Deployment | Europe / UK / EMEA (London, United Kingdom) | 800 | [Apply](https://jobs.ashbyhq.com/notion/4703011f-01cf-4561-8a5a-40bd8e655264) |
| **4.44/5** | `Good Match` | **Datadog** | Commercial Sales Engineer | Solutions & Deployment | Europe Target (ES/NL/DE/IE) (Dublin, Ireland) | 5000 | [Apply](https://careers.datadoghq.com/detail/8484994/?gh_jid=8484994) |
| **4.42/5** | `Good Match` | **Celonis** | Applied Value Engineer | Solutions & Deployment | Europe / UK / EMEA (London, United Kingdom) | 3000 | [Apply](https://job-boards.greenhouse.io/celonis/jobs/7958952003?gh_jid=7958952003) |
| **4.42/5** | `Good Match` | **Celonis** | Applied Value Engineer - AI and Pre-Sales Consultant | Solutions & Deployment | Europe / UK / EMEA (London, United Kingdom) | 3000 | [Apply](https://job-boards.greenhouse.io/celonis/jobs/8067893003?gh_jid=8067893003) |
| **4.42/5** | `Good Match` | **n8n** | Deployment Strategist \| Remote \| Europe | Solutions & Deployment | Europe Target (ES/NL/DE/IE) (Berlin, Germany) | 85 | [Apply](https://jobs.ashbyhq.com/n8n/8efd42da-94f8-4623-bdde-795edec5ce86) |

*Showing top 30 of 109 Career-Santi qualified startup roles (≥3.5/5).*
<!-- RADAR_TABLE:END -->
