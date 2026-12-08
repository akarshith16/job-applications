# Akarshith's Startup Role Radar

Personalized, auto-updating startup job radar built for **Akarshith Reddy** (B.E. Mechanical Engineering + Master in Management in Digital Strategy & Transformation at IE Business School, ~1.5 yrs experience).

Unlike generic job boards or raw scrapers, this radar scans **YC 2023–2027 startups**, **European & Global startup ATS boards (Ashby, Greenhouse, Lever)**, **HN Who Is Hiring**, and **Sifted / EU-Startups / TechFundingNews / Inc42 / TechCrunch RSS** every 6 hours — and **filters out senior/staff/unrelated roles**, keeping only roles that genuinely match your experience (`0–3 yrs`), tracks, and target regions.

---

## Live Snapshot

<!-- RADAR_STATS:START -->
- **Last Auto-Sync:** `2026-12-08T23:03:06Z`
- **Raw Startup Roles Scanned:** `5075` roles across `867` startups
- **Career Santi Qualified Roles (≥3.5/5):** `51` roles (**7** Apply Immediately ≥4.5/5 • **43** Good Match ≥4.0/5 • **51** EU / India / Worldwide)
- **Matched Tracks:** BizOps, Strategy & Ops (`22`), Solutions & Deployment (`18`), Data, Growth & Analytics (`6`), Climate, EV & Industrial (`3`), Founder's Assoc & CoS (`2`)
- **Geo Fit Breakdown:** Europe / UK / EMEA (`22`), Europe Target (ES/NL/DE/IE) (`15`), India / APAC (`13`), Worldwide / Anywhere (`1`)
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
| **4.6/5** | `Apply Immediately` | **Dust** | RevOps | BizOps, Strategy & Ops | Europe / UK / EMEA (Paris) | 35 | [Apply](https://jobs.ashbyhq.com/dust/35d21c5b-907d-4be4-a7fb-6e7bf85d4dbc) |
| **4.57/5** | `Apply Immediately` | **DataSnipper** | Revenue Operations Manager | BizOps, Strategy & Ops | Europe Target (ES/NL/DE/IE) (Amsterdam) | 350 | [Apply](https://jobs.ashbyhq.com/datasnipper/91829e32-7fea-4b51-a369-789e90bfefd5) |
| **4.53/5** | `Apply Immediately` | **Modal Labs** | Revenue Operations | BizOps, Strategy & Ops | Europe / UK / EMEA (London) | 45 | [Apply](https://jobs.ashbyhq.com/modal/21227978-6373-480f-a700-53cad135d8c4) |
| **4.53/5** | `Apply Immediately` | **Modal Labs** | Revenue Operations | BizOps, Strategy & Ops | Europe / UK / EMEA (Stockholm) | 45 | [Apply](https://jobs.ashbyhq.com/modal/071da781-5891-4db4-8a71-0e5f86f2b46f) |
| **4.52/5** | `Apply Immediately` | **Comena** | Founder's Associate | Founder's Assoc & CoS | Europe Target (ES/NL/DE/IE) (Munich) | 8 | [Apply](https://jobs.ashbyhq.com/comena/fcba4825-dc4f-431a-8831-c4bcd0cad7b6) |
| **4.5/5** | `Apply Immediately` | **Celonis** | Value Engineer | Solutions & Deployment | Europe Target (ES/NL/DE/IE) (Amsterdam, Netherlands) | 3000 | [Apply](https://job-boards.greenhouse.io/celonis/jobs/8218386003?gh_jid=8218386003) |
| **4.5/5** | `Apply Immediately` | **Mollie** | Solution Engineer I | Solutions & Deployment | Europe Target (ES/NL/DE/IE) (Amsterdam) | 750 | [Apply](https://jobs.ashbyhq.com/mollie/65ce6d8d-1ea4-47b7-a148-ae8b0812ee72) |
| **4.48/5** | `Good Match` | **Flexport** | Global Operations Associate - Ocean Freight | BizOps, Strategy & Ops | Europe / UK / EMEA (København, Capital Region of Denmark, Denmark) | 2500 | [Apply](https://job-boards.greenhouse.io/flexport/jobs/8195554) |
| **4.47/5** | `Good Match` | **DataSnipper** | GTM Engineer | Climate, EV & Industrial | Europe Target (ES/NL/DE/IE) (Amsterdam) | 350 | [Apply](https://jobs.ashbyhq.com/datasnipper/5820263e-a066-4217-a0b2-6ce8eaad663d) |
| **4.45/5** | `Good Match` | **Celonis** | Associate (AI) Solution Consultant | Solutions & Deployment | India / APAC (Bangalore, India) | 3000 | [Apply](https://job-boards.greenhouse.io/celonis/jobs/7784391003?gh_jid=7784391003) |
| **4.45/5** | `Good Match` | **Celonis** | Associate Technology Consultant - Galaxy Graduate Program | Solutions & Deployment | India / APAC (Bangalore, India) | 3000 | [Apply](https://job-boards.greenhouse.io/celonis/jobs/8203121003?gh_jid=8203121003) |
| **4.42/5** | `Good Match` | **Celonis** | Applied Value Engineer | Solutions & Deployment | Europe / UK / EMEA (London, United Kingdom) | 3000 | [Apply](https://job-boards.greenhouse.io/celonis/jobs/7958952003?gh_jid=7958952003) |
| **4.42/5** | `Good Match` | **Celonis** | Applied Value Engineer - AI and Pre-Sales Consultant | Solutions & Deployment | Europe / UK / EMEA (London, United Kingdom) | 3000 | [Apply](https://job-boards.greenhouse.io/celonis/jobs/8067893003?gh_jid=8067893003) |
| **4.42/5** | `Good Match` | **Intercom** | Forward Deployed Engineer | Solutions & Deployment | Europe Target (ES/NL/DE/IE) (Dublin, Ireland; London, England) | 900 | [Apply](https://job-boards.greenhouse.io/intercom/jobs/7556413) |
| **4.4/5** | `Good Match` | **Celonis** | Client Engagement Manager - AI-Driven Transformation & Process Intelligence ( (Pharma/Life-Sciences) | Climate, EV & Industrial | Europe / UK / EMEA (Zürich, Switzerland) | 3000 | [Apply](https://job-boards.greenhouse.io/celonis/jobs/8228381003?gh_jid=8228381003) |
| **4.37/5** | `Good Match` | **Legora (Leya)** | Solutions Engineer Associate | Solutions & Deployment | Europe / UK / EMEA (Stockholm HQ) | 75 | [Apply](https://jobs.ashbyhq.com/legora/62ee78da-c4ce-490c-a97c-43a019730df6) |
| **4.36/5** | `Good Match` | **Sarvam AI** | Deployment Strategist I | Solutions & Deployment | India / APAC (Mumbai) | 65 | [Apply](https://jobs.ashbyhq.com/sarvam/9d8a0c6b-c391-46bf-960d-1b733f999863) |
| **4.36/5** | `Good Match` | **Celonis** | AI & Value Transformation Consultant (Supply Chain & Manufacturing) | BizOps, Strategy & Ops | Europe / UK / EMEA (London, United Kingdom) | 3000 | [Apply](https://job-boards.greenhouse.io/celonis/jobs/7742453003?gh_jid=7742453003) |
| **4.36/5** | `Good Match` | **n8n** | Forward Deployed Engineer - EMEA | Solutions & Deployment | Europe Target (ES/NL/DE/IE) (Germany) | 85 | [Apply](https://jobs.ashbyhq.com/n8n/c9fc97fa-a473-4133-b3cb-502785649ecd) |
| **4.35/5** | `Good Match` | **Watershed** | Forward deployed engineer, energy | Solutions & Deployment | Europe / UK / EMEA (London) | 150 | [Apply](https://jobs.ashbyhq.com/Watershed/3b1571b8-e6f2-49c6-9085-15f5f4492508) |
| **4.34/5** | `Good Match` | **ElevenLabs** | GTM Enablement - Onboarding & Operations | BizOps, Strategy & Ops | Worldwide / Anywhere (Remote) | 120 | [Apply](https://jobs.ashbyhq.com/ElevenLabs/24710bb7-62de-48d4-82c5-748c0d8aade2) |
| **4.33/5** | `Good Match` | **Legora (Leya)** | GTM Manager (SMB) | BizOps, Strategy & Ops | Europe / UK / EMEA (London) | 75 | [Apply](https://jobs.ashbyhq.com/legora/825cc73e-96c3-456d-a422-19e611426dba) |
| **4.33/5** | `Good Match` | **Legora (Leya)** | GTM Revenue Specialist | BizOps, Strategy & Ops | Europe / UK / EMEA (Stockholm HQ) | 75 | [Apply](https://jobs.ashbyhq.com/legora/82677b74-52e3-4765-8c1f-28865be8ff88) |
| **4.33/5** | `Good Match` | **ElevenLabs** | Marketplace Operations | BizOps, Strategy & Ops | Europe / UK / EMEA (United Kingdom) | 120 | [Apply](https://jobs.ashbyhq.com/ElevenLabs/b3dd0a00-6223-405b-9064-8619e98fa6e6) |
| **4.33/5** | `Good Match` | **Plane** | GTM Engineer | BizOps, Strategy & Ops | India / APAC (India) | 40 | [Apply](https://jobs.ashbyhq.com/plane/b62a4d81-db95-40e8-9570-1a8efd9ec0b5) |
| **4.33/5** | `Good Match` | **Attio** | Solutions Engineer [Pre and Post-Sales] - SMB | Solutions & Deployment | Europe / UK / EMEA (London) | 65 | [Apply](https://jobs.ashbyhq.com/attio/010b8206-5968-4a03-8052-d9339762f766) |
| **4.32/5** | `Good Match` | **Bolna AI** | Conversation Quality Analyst | Data, Growth & Analytics | India / APAC (Bengaluru) | 21 | [Apply](https://jobs.ashbyhq.com/bolna/13723577-e495-4ba5-b604-356d9465ff03) |
| **4.31/5** | `Good Match` | **Celonis** | AI and Value Transformation Consultant | Climate, EV & Industrial | Europe / UK / EMEA (London, United Kingdom) | 3000 | [Apply](https://job-boards.greenhouse.io/celonis/jobs/7742474003?gh_jid=7742474003) |
| **4.31/5** | `Good Match` | **Flexport** | Global Operations Associate | BizOps, Strategy & Ops | Europe Target (ES/NL/DE/IE) (Amsterdam, Netherlands) | 2500 | [Apply](https://job-boards.greenhouse.io/flexport/jobs/8378837) |
| **4.29/5** | `Good Match` | **Celonis** | Analytics Engineer_IC2 | Data, Growth & Analytics | India / APAC (Bangalore, India) | 3000 | [Apply](https://job-boards.greenhouse.io/celonis/jobs/8198070003?gh_jid=8198070003) |

*Showing top 30 of 51 Career-Santi qualified startup roles (≥3.5/5).*
<!-- RADAR_TABLE:END -->
