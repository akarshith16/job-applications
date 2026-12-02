import tempfile
import unittest
from pathlib import Path

import filter as radar_filter
import link_checker
import matcher
import sync_startups
import tailor_cv
import updater
import visa_intel


class TestStartupRoleRadar(unittest.TestCase):
    def test_career_santi_scoring_no_internships_and_visa_guardrails(self) -> None:
        profile = matcher.load_profile()

        # 1. Strong full-time match in Madrid / Europe
        r_good = {
            "Company": "Invopop",
            "Company Layer": "Startup",
            "Role/Title": "Founder's Associate — Strategy & Operations",
            "Team Size": "15",
            "Location": "Madrid, Spain",
            "Geo Scope": "EMEA / Europe",
            "Salary / Equity": "€48k–€55k + Equity",
            "One-Liner": "Open-source e-invoicing API",
        }
        ev_good = matcher.evaluate_role_for_candidate(
            r_good,
            desc_plain=(
                "0-2 years experience. Responsibilities include GTM, pricing, market sizing, SQL analytics, "
                "AI workflow automation, supply chain & operations improvements, and stakeholder demos."
            ),
            profile=profile,
        )
        self.assertTrue(ev_good["is_matched"])
        self.assertEqual(ev_good["Personal Track"], "Founder's Assoc & CoS")
        self.assertGreaterEqual(ev_good["Santi Score"], 4.4)

        # 2. Internships & working students MUST be rejected (Full-Time Only guardrail)
        for intern_title in (
            "Founder's Associate Intern",
            "AI & Management Consulting Internship",
            "Working Student Business Operations",
            "Werkstudent Data Analytics",
            "Prácticas Digital Strategy",
        ):
            ev_int = matcher.evaluate_role_for_candidate(
                {"Company": "Enpal", "Role/Title": intern_title, "Team Size": "80", "Location": "Berlin, Germany", "Geo Scope": "EMEA / Europe"},
                desc_plain="SQL, analytics, operations, strategy.",
                profile=profile,
            )
            self.assertFalse(ev_int["is_matched"], f"Internship should be rejected: {intern_title}")

        # 3. JD stating no visa sponsorship MUST be blocked
        v_blocked = visa_intel.evaluate_job_visa_fit(
            "Candidates must already have the right to work without visa sponsorship.",
            "Europe Target (ES/NL/DE/IE)",
            {"company_visa_verdict": "Confirmed Past Sponsor", "can_sponsor": "Yes (Verified)"},
        )
        self.assertTrue(v_blocked["visa_blocked"])
        ev_novisa = matcher.evaluate_role_for_candidate(
            r_good,
            desc_plain="SQL, strategy, operations. Without visa sponsorship.",
            profile=profile,
            visa_info=v_blocked,
        )
        self.assertFalse(ev_novisa["is_matched"])

        # 4. Registry + News analyzer checks
        reg = {"nl_ind": {"adyen", "mollie"}, "uk_gov": {"monzo"}}
        intel = visa_intel.analyze_companies_visa_outlook(
            [
                {"Company": "Adyen", "Company Layer": "Proven Visa Sponsor", "Stage": "Public FinTech", "Team Size": "4000"},
                {"Company": "LayoffCo", "Company Layer": "Startup", "Stage": "Series A", "Team Size": "50"},
            ],
            reg,
            fetch_news=True,
            fetch_text_fn=lambda url, timeout=8: (
                "<rss><channel><item><title>Adyen expands Amsterdam HQ and hiring</title><link>https://x.test/1</link></item></channel></rss>"
                if "Adyen" in url
                else "<rss><channel><item><title>LayoffCo announces 30% layoffs and hiring freeze</title><link>https://x.test/2</link></item></channel></rss>"
            ),
        )
        self.assertEqual(intel["adyen"]["can_sponsor"], "Yes (Verified)")
        self.assertTrue(intel["layoffco"]["has_layoff_risk"])
        self.assertEqual(intel["layoffco"]["can_sponsor"], "Caution")

        # 5. Language Requirement Intelligence (JD written in DE/IT, explicit fluency, & Role+Country decision)
        ev_de_jd = matcher.evaluate_role_for_candidate(
            {"Company": "Enpal", "Role/Title": "Founder's Associate (w/m/d)", "Team Size": "180", "Location": "Berlin", "Geo Scope": "EMEA / Europe"},
            desc_plain="Unser Ziel ist eine Solaranlage auf jedem Dach, mit dir für Aufgaben im Profil und Erfahrung.",
            profile=profile,
        )
        self.assertFalse(ev_de_jd["is_matched"])
        self.assertIn("German Required", ev_de_jd["Language Verdict"])

        ev_es_req = matcher.evaluate_role_for_candidate(
            {"Company": "Cabify", "Role/Title": "Business Operations Associate", "Team Size": "100", "Location": "Madrid, Spain", "Geo Scope": "EMEA / Europe"},
            desc_plain="Requirements: Fluent Spanish and English required. SQL, Excel, operations.",
            profile=profile,
        )
        self.assertFalse(ev_es_req["is_matched"])
        self.assertIn("Spanish Fluency Required", ev_es_req["Language Verdict"])

        ev_munich_gtm = matcher.evaluate_role_for_candidate(
            {"Company": "Legora", "Role/Title": "GTM Associate - Munich", "Team Size": "75", "Location": "Munich", "Geo Scope": "EMEA / Europe"},
            desc_plain="0-2 years experience. GTM strategy, client demos, pricing, AI workflows.",
            profile=profile,
        )
        self.assertEqual(ev_munich_gtm["Local Lang Needed"], "Likely Yes (Check JD)")

        ev_nl_internal = matcher.evaluate_role_for_candidate(
            {"Company": "DataSnipper", "Role/Title": "Revenue Operations Manager", "Team Size": "350", "Location": "Amsterdam", "Geo Scope": "EMEA / Europe"},
            desc_plain="1-2 years experience. Revenue operations, CRM, SQL dashboards, analytics.",
            profile=profile,
        )
        self.assertEqual(ev_nl_internal["Local Lang Needed"], "No (English OK)")

        # 6. Hard domain blockers & irrelevant roles rejected (incl. 5+ yr PM, Enterprise Sales Exec, SWE JD, Unqualified Manager)
        for title, loc, geo, desc in (
            ("Associate Commercial Counsel", "Berlin, Germany", "EMEA / Europe", "Law degree."),
            ("GRC Analyst", "Remote", "Worldwide / Anywhere", "SOC2 compliance."),
            ("Enterprise Sales Executive, Manufacturing", "London", "EMEA / Europe", "Quota carrying enterprise AE."),
            ("Product Manager, E-Invoicing", "Dublin, Ireland", "EMEA / Europe", "Required 5+ years of product management experience."),
            ("Strategy & Operations Manager", "Dublin", "EMEA / Europe", "Strategy and operations across banking."),
            ("Forward Deployed Engineer", "London", "EMEA / Europe", "Requires 3+ years production software engineering, TypeScript, React, Kubernetes."),
            ("Forward Deployed Engineer (Audit experience required)", "Amsterdam", "EMEA / Europe", "Audit experience required."),
            ("Lead Deployment Strategist - EMEA", "Germany", "EMEA / Europe", "7+ years of experience in customer-facing roles and 2+ years of experience leading teams."),
            ("Field Sales Associate - Lombardia", "Milan, Italy", "EMEA / Europe", "Door to door."),
            ("Senior Director of Business Operations", "Munich, Germany", "EMEA / Europe", "Minimum 7+ years experience."),
        ):
            ev_bad = matcher.evaluate_role_for_candidate(
                {"Company": "TestCo", "Role/Title": title, "Team Size": "25", "Location": loc, "Geo Scope": geo},
                desc_plain=desc,
                profile=profile,
            )
            self.assertFalse(ev_bad["is_matched"], f"Expected rejection for {title}")

    def test_mocked_sync_filter_rss_links_and_tailor(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            sources = tdir / "sources.json"
            sources.write_text(
                '{"ashby_boards":[{"slug":"invopop","organization":"Invopop","company_layer":"Startup","vc_backers":"Kibo","stage":"Seed","batch":"Seed","team_size":15,"region":"Spain"}],'
                '"greenhouse_boards":[{"slug":"adyen","organization":"Adyen","company_layer":"Proven Visa Sponsor","vc_backers":"Public","stage":"Public FinTech","batch":"NL IND","team_size":4000,"region":"Netherlands"}],'
                '"yc_oss":{"enabled":true,"hiring_url":"https://yc.test/hiring.json","batches_include":["2026"],"max_team_size":50,"probe_ats_limit":5,"probe_team_size_cap":30},'
                '"hn_hiring":{"enabled":true,"search_url":"https://hn.test/search","item_url_template":"https://hn.test/item/{id}","max_items":5},'
                '"funding_rss":[{"name":"Sifted EU","url":"https://rss.test/eu","region":"Europe"}]}',
                encoding="utf-8",
            )

            def fake_json(url: str):
                if "ashbyhq.com" in url and "invopop" in url:
                    return {
                        "jobs": [
                            {
                                "title": "Business Operations Associate",
                                "jobUrl": "https://jobs.ashbyhq.com/invopop/1",
                                "location": "Madrid, Spain",
                                "isRemote": True,
                                "publishedAt": "2026-11-28",
                                "descriptionPlain": "0-2 years experience. Responsibilities: SQL, AI automation, ROI modeling, €45,000 - €55,000 + equity.",
                            },
                            {
                                "title": "Business Operations Intern",
                                "jobUrl": "https://jobs.ashbyhq.com/invopop/2",
                                "location": "Madrid, Spain",
                                "isRemote": True,
                                "publishedAt": "2026-11-28",
                                "descriptionPlain": "Summer internship.",
                            },
                        ]
                    }
                if "greenhouse" in url and "adyen" in url:
                    return {
                        "jobs": [
                            {
                                "title": "Junior Implementation Consultant",
                                "absolute_url": "https://boards.greenhouse.io/adyen/jobs/5",
                                "location": {"name": "Amsterdam, Netherlands"},
                                "updated_at": "2026-11-29",
                                "content": "1+ years experience. Visa sponsorship available. Client solutions, API integrations, SQL.",
                            }
                        ]
                    }
                if "yc.test" in url:
                    return [{"id": 1, "name": "ClimaOps", "slug": "climaops", "batch": "Winter 2026", "team_size": 8, "stage": "Seed", "industries": ["Climate"], "one_liner": "Carbon supply chain platform", "website": "https://climaops.dev", "launched_at": 1795800000}]
                if "greenhouse" in url and "climaops" in url:
                    return {
                        "jobs": [
                            {
                                "title": "Climate Operations & Strategy Associate",
                                "absolute_url": "https://boards.greenhouse.io/climaops/jobs/9",
                                "location": {"name": "Anywhere"},
                                "updated_at": "2026-11-29",
                                "content": "Early-career MiM/Engineering grad. Supply chain, sustainability, analytics, and GTM.",
                            }
                        ]
                    }
                if "hn.test/search" in url:
                    return {"hits": [{"objectID": "999", "title": "Ask HN: Who is hiring? (November 2026)"}]}
                if "hn.test/item" in url:
                    return {"children": [{"id": 1001, "author": "founder_leo", "text": "ClimaOps (YC W26) | Founder's Associate | Europe Remote | founders@climaops.dev", "created_at": "2026-11-20"}]}
                raise ValueError("not found")

            def fake_text(url: str, timeout: int = 8):
                return '<?xml version="1.0"?><rss><channel><item><title>Adyen expands Amsterdam hiring</title><link>https://sifted.eu/adyen</link><pubDate>2026-11-28</pubDate></item></channel></rss>'

            res = sync_startups.sync_all_startups(
                sources,
                fetch_json=fake_json,
                fetch_text=fake_text,
                registries={"nl_ind": {"adyen"}, "uk_gov": set()},
                fetch_visa_news=False,
            )
            self.assertEqual(res["raw_jobs_scanned"], 4)
            # Intern dropped, 3 full-time qualified roles remain
            self.assertEqual(len(res["jobs"]), 3)
            sponsor_roles = radar_filter.filter_jobs(res["jobs"], layer="Sponsor", can_sponsor=True)
            self.assertEqual(len(sponsor_roles), 1)
            self.assertEqual(sponsor_roles[0]["Company"], "Adyen")

            rss_p = tdir / "feed.xml"
            updater.generate_rss_feed(res["jobs"], rss_path=rss_p)
            self.assertIn("Adyen", rss_p.read_text(encoding="utf-8"))

            lh = link_checker.check_links_health(
                ["https://invopop.com", "https://dead.invalid/404"],
                tdir / "link_health.json",
                probe_fn=lambda u, t: {"status": "ok" if "invopop" in u else "broken", "code": 200 if "invopop" in u else 404},
            )
            self.assertEqual(lh["summary"]["ok"], 1)
            self.assertEqual(lh["summary"]["broken"], 1)

            pkt = tailor_cv.generate_packet(res["jobs"][0], out_dir=tdir / "gen", compile_pdf=False)
            self.assertEqual(len(pkt["projects"]), 3)
            self.assertTrue(Path(pkt["outreach_txt"]).exists())


if __name__ == "__main__":
    unittest.main()
