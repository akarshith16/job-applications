# Akarshith's Startup Role Radar

Personalized, auto-updating startup job radar built for **Akarshith Reddy** (B.E. Mechanical Engineering + Master in Management in Digital Strategy & Transformation at IE Business School, ~1.5 yrs experience).

Unlike generic job boards or raw scrapers, this radar scans **YC 2023–2027 startups**, **European & Global startup ATS boards (Ashby, Greenhouse, Lever)**, **HN Who Is Hiring**, and **Sifted / EU-Startups / TechFundingNews / Inc42 / TechCrunch RSS** every 6 hours — and **filters out senior/staff/unrelated roles**, keeping only roles that genuinely match your experience (`0–3 yrs`), tracks, and target regions.

---

## Live Snapshot

<!-- RADAR_STATS:START -->
- **Last Auto-Sync:** `2026-12-02T02:51:36Z`
- **Raw Startup Roles Scanned:** `5117` roles across `876` startups
- **Career Santi Qualified Roles (≥3.5/5):** `128` roles (**14** Apply Immediately ≥4.5/5 • **94** Good Match ≥4.0/5 • **128** EU / India / Worldwide)
- **Matched Tracks:** BizOps, Strategy & Ops (`51`), Solutions & Deployment (`40`), Product & AI Ops (`16`), Founder's Assoc & CoS (`8`), Data, Growth & Analytics (`8`), Climate, EV & Industrial (`5`)
- **Geo Fit Breakdown:** Europe Target (ES/NL/DE/IE) (`48`), Europe / UK / EMEA (`43`), India / APAC (`22`), Worldwide / Anywhere (`15`)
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
| **4.66/5** | `Apply Immediately` | **incident.io** | Founders Associate (Product) | Founder's Assoc & CoS | Europe / UK / EMEA (London) | 75 | [Apply](https://jobs.ashbyhq.com/incident/5f72d65f-e474-44b4-b9ee-36b24ac3e80d) |
| **4.6/5** | `Apply Immediately` | **Legora (Leya)** | GTM Associate - Munich | BizOps, Strategy & Ops | Europe Target (ES/NL/DE/IE) (Munich) | 75 | [Apply](https://jobs.ashbyhq.com/legora/fe1faac6-5252-40b0-bb5f-35ef11c08af6) |
| **4.58/5** | `Apply Immediately` | **Enpal** | Founder's Associate (w/m/d) | Founder's Assoc & CoS | Europe Target (ES/NL/DE/IE) (Berlin) | 180 | [Apply](https://jobs.ashbyhq.com/enpal/a314b487-691b-4c0f-a65e-f63f42493f21) |
| **4.56/5** | `Apply Immediately` | **Monzo** | Strategy & Operations Manager | BizOps, Strategy & Ops | Europe Target (ES/NL/DE/IE) (Dublin) | 3000 | [Apply](https://job-boards.greenhouse.io/monzo/jobs/8411444) |
| **4.55/5** | `Apply Immediately` | **Aries Global** | Founder's Associate | Founder's Assoc & CoS | Europe / UK / EMEA (London) | 25 | [Apply](https://jobs.ashbyhq.com/ariesglobal/d348fcee-7199-4917-97e3-47cf8d5e576a) |
| **4.55/5** | `Apply Immediately` | **Modal Labs** | Revenue Operations | BizOps, Strategy & Ops | Europe / UK / EMEA (London) | 45 | [Apply](https://jobs.ashbyhq.com/modal/21227978-6373-480f-a700-53cad135d8c4) |
| **4.55/5** | `Apply Immediately` | **Modal Labs** | Revenue Operations | BizOps, Strategy & Ops | Europe / UK / EMEA (Stockholm) | 45 | [Apply](https://jobs.ashbyhq.com/modal/071da781-5891-4db4-8a71-0e5f86f2b46f) |
| **4.54/5** | `Apply Immediately` | **n8n** | Lead Deployment Strategist - EMEA | Solutions & Deployment | Europe Target (ES/NL/DE/IE) (Germany) | 85 | [Apply](https://jobs.ashbyhq.com/n8n/b3d7abe0-8766-4a75-9018-2f38cabe01c0) |
| **4.54/5** | `Apply Immediately` | **Flai** | Implementation Manager, Sales CRM | Solutions & Deployment | Worldwide / Anywhere (Remote) | 10 | [Apply](https://jobs.ashbyhq.com/flai/62b8afb0-67c6-434c-beca-266771aaaa67) |
| **4.53/5** | `Apply Immediately` | **Dust** | Technical Solutions Engineer, Pre-Sales (UK) | Solutions & Deployment | Europe / UK / EMEA (London) | 35 | [Apply](https://jobs.ashbyhq.com/dust/49b81a40-0209-4e99-bca4-713920a87d37) |
| **4.52/5** | `Apply Immediately` | **Reonic** | Founders Associate Talent & Scaling (AI x Greentech) (m/f/d) | Founder's Assoc & CoS | Europe Target (ES/NL/DE/IE) (Berlin) | 25 | [Apply](https://jobs.ashbyhq.com/reonic/fdf93229-1283-4cfc-aa7f-fd3ea3970c33) |
| **4.52/5** | `Apply Immediately` | **Comena** | Founder's Associate | Founder's Assoc & CoS | Europe Target (ES/NL/DE/IE) (Munich) | 8 | [Apply](https://jobs.ashbyhq.com/comena/fcba4825-dc4f-431a-8831-c4bcd0cad7b6) |
| **4.52/5** | `Apply Immediately` | **Flexport** | Global Operations Associate | BizOps, Strategy & Ops | Europe Target (ES/NL/DE/IE) (Barcelona, Spain) | 2500 | [Apply](https://job-boards.greenhouse.io/flexport/jobs/8204147) |
| **4.5/5** | `Apply Immediately` | **Mollie** | Solution Engineer I | Solutions & Deployment | Europe Target (ES/NL/DE/IE) (Amsterdam) | 750 | [Apply](https://jobs.ashbyhq.com/mollie/65ce6d8d-1ea4-47b7-a148-ae8b0812ee72) |
| **4.49/5** | `Good Match` | **Reonic** | GTM Academy (AI x Greentech) (m/f/d) | BizOps, Strategy & Ops | Europe Target (ES/NL/DE/IE) (Berlin) | 25 | [Apply](https://jobs.ashbyhq.com/reonic/78e83c41-6046-4826-9024-0f3ee48875da) |
| **4.48/5** | `Good Match` | **Enpal** | Associate Venture Development – Commercial Product Energy (w/m/d) | Climate, EV & Industrial | Europe Target (ES/NL/DE/IE) (Berlin) | 180 | [Apply](https://jobs.ashbyhq.com/enpal/ac1490bc-982b-4df6-9841-ad680b6536d0) |
| **4.48/5** | `Good Match` | **Flexport** | Global Operations Associate - Ocean Freight | BizOps, Strategy & Ops | Europe / UK / EMEA (København, Capital Region of Denmark, Denmark) | 2500 | [Apply](https://job-boards.greenhouse.io/flexport/jobs/8195554) |
| **4.48/5** | `Good Match` | **Dust** | RevOps | BizOps, Strategy & Ops | Europe / UK / EMEA (Paris) | 35 | [Apply](https://jobs.ashbyhq.com/dust/35d21c5b-907d-4be4-a7fb-6e7bf85d4dbc) |
| **4.47/5** | `Good Match` | **Enpal** | Business Operations Associate (m/f/d) | BizOps, Strategy & Ops | Europe Target (ES/NL/DE/IE) (Berlin) | 180 | [Apply](https://jobs.ashbyhq.com/enpal/7e8db127-eff4-4491-8a26-00185f4ba1dc) |
| **4.47/5** | `Good Match` | **Enpal** | Junior Sales Operations Manager (w/m/d) | BizOps, Strategy & Ops | Europe Target (ES/NL/DE/IE) (Berlin) | 180 | [Apply](https://jobs.ashbyhq.com/enpal/764926a9-5f71-4e37-a5b7-fcfc09041aba) |
| **4.47/5** | `Good Match` | **Enpal** | Junior Operations Specialist (w/m/d) | BizOps, Strategy & Ops | Europe Target (ES/NL/DE/IE) (Berlin) | 180 | [Apply](https://jobs.ashbyhq.com/enpal/376045d8-d08c-400a-a3ed-c942035eeda5) |
| **4.46/5** | `Good Match` | **Monzo** | Product Operations Manager | BizOps, Strategy & Ops | Europe / UK / EMEA (London) | 3000 | [Apply](https://job-boards.greenhouse.io/monzo/jobs/8392439) |
| **4.45/5** | `Good Match` | **Enpal** | Revenue Operations Analyst | BizOps, Strategy & Ops | Europe / UK / EMEA (Milan) | 180 | [Apply](https://jobs.ashbyhq.com/enpal/52b330a1-a78d-4c06-a9c6-99b9351ffe12) |
| **4.45/5** | `Good Match` | **Reonic** | Growth Product Manager - UK (AI x Greentech) (m/f/d) | Product & AI Ops | Europe Target (ES/NL/DE/IE) (Berlin) | 25 | [Apply](https://jobs.ashbyhq.com/reonic/451974a6-bd7f-4fff-a2b0-5da1d6d1eb97) |
| **4.45/5** | `Good Match` | **DataSnipper** | Revenue Operations Manager | BizOps, Strategy & Ops | Europe Target (ES/NL/DE/IE) (Amsterdam) | 350 | [Apply](https://jobs.ashbyhq.com/datasnipper/91829e32-7fea-4b51-a369-789e90bfefd5) |
| **4.42/5** | `Good Match` | **Enpal** | Associate Venture Development – Commercial Energy Solutions (w/m/d) | Climate, EV & Industrial | Europe Target (ES/NL/DE/IE) (Berlin) | 180 | [Apply](https://jobs.ashbyhq.com/enpal/0e9c6e0c-7313-4cdf-b007-d139285f176c) |
| **4.42/5** | `Good Match` | **n8n** | GTM Engineer | Solutions & Deployment | Europe Target (ES/NL/DE/IE) (Germany) | 85 | [Apply](https://jobs.ashbyhq.com/n8n/af707f90-2721-4b72-bf19-23520e3a8f2d) |
| **4.42/5** | `Good Match` | **Intercom** | Forward Deployed Engineer | Solutions & Deployment | Europe Target (ES/NL/DE/IE) (Dublin, Ireland; London, England) | 900 | [Apply](https://job-boards.greenhouse.io/intercom/jobs/7556413) |
| **4.42/5** | `Good Match` | **Intercom** | GTM Engineer (Applied AI) | Solutions & Deployment | Europe Target (ES/NL/DE/IE) (Dublin, Ireland; London, England) | 900 | [Apply](https://job-boards.greenhouse.io/intercom/jobs/7749323) |
| **4.38/5** | `Good Match` | **BlaBlaCar** | Strategy & Business Analyst | BizOps, Strategy & Ops | Europe / UK / EMEA (Paris, France) | 800 | [Apply](https://jobs.lever.co/blablacar/e239510e-b6fc-4992-a302-e7e30eaa6373) |

*Showing top 30 of 128 Career-Santi qualified startup roles (≥3.5/5).*
<!-- RADAR_TABLE:END -->
