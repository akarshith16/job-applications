import tempfile
import unittest
from pathlib import Path

import filter as radar_filter
import link_checker
import matcher
import sync_startups
import tailor_cv
import updater


class TestStartupRoleRadar(unittest.TestCase):
    def test_career_santi_scoring_and_blockers(self) -> None:
        profile = matcher.load_profile()

        # 1. Strong match: Founder's Associate in Madrid / Europe with rich JD
        r_good = {
            "Company": "Invopop",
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
        self.assertIn(ev_good["Verdict"], ("Apply Immediately", "Good Match"))
        self.assertIn("Europe Target", ev_good["Geo Fit"])

        # 2. Hard blockers & irrelevant roles that previously slipped in must be rejected
        irrelevant_cases = [
            ("Associate Commercial Counsel", "Berlin, Germany", "EMEA / Europe", "Law degree and bar admission."),
            ("GRC Analyst", "Remote", "Worldwide / Anywhere", "SOC2 compliance auditing."),
            ("Compliance and Prevention Associate (Complaints Management)", "Berlin, Germany", "EMEA / Europe", "Handle complaints."),
            ("Field Sales Associate - Lombardia", "Milan, Italy", "EMEA / Europe", "Door to door merchant onboarding."),
            ("Internal Communications Manager", "London, UK", "EMEA / Europe", "Internal employee comms."),
            ("Internship - Search Backend Infra Engineer", "London, UK", "EMEA / Europe", "C++ distributed search systems."),
            ("Billing Operations Analyst (Maternity Cover)", "Madrid, Spain", "EMEA / Europe", "Maternity cover billing."),
            ("Senior Director of Business Operations", "Munich, Germany", "EMEA / Europe", "Minimum 7+ years experience."),
            ("Associate Technology Consultant (German/French Speaking)", "Berlin, Germany", "EMEA / Europe", "0-2 years experience."),
        ]
        for title, loc, geo, desc in irrelevant_cases:
            ev_bad = matcher.evaluate_role_for_candidate(
                {"Company": "TestCo", "Role/Title": title, "Team Size": "25", "Location": loc, "Geo Scope": geo},
                desc_plain=desc,
                profile=profile,
            )
            self.assertFalse(ev_bad["is_matched"], f"Expected Career Santi rejection for {title} ({ev_bad})")

        # 3. Solutions / Deployment hybrid role should pass cleanly
        r_sol = {
            "Company": "n8n",
            "Role/Title": "Junior Solutions Engineer",
            "Team Size": "85",
            "Location": "Berlin, Germany (Hybrid)",
            "Geo Scope": "EMEA / Europe",
        }
        ev_sol = matcher.evaluate_role_for_candidate(
            r_sol,
            desc_plain="1-2 years experience. Responsibilities: build AI workflow demos, Python/SQL integrations, client ROI cases, and stakeholder discovery.",
            profile=profile,
        )
        self.assertTrue(ev_sol["is_matched"])
        self.assertEqual(ev_sol["Personal Track"], "Solutions & Deployment")
        self.assertGreaterEqual(ev_sol["Santi Score"], 4.0)
        self.assertIn("AstraZeneca", ev_sol["Matched Projects"])

    def test_mocked_sync_filter_rss_links_and_tailor(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            sources = tdir / "sources.json"
            sources.write_text(
                '{"ashby_boards":[{"slug":"invopop","organization":"Invopop","vc_backers":"Kibo","stage":"Seed","batch":"Seed","team_size":15,"region":"Spain"}],'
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
                                "title": "GRC Analyst",
                                "jobUrl": "https://jobs.ashbyhq.com/invopop/2",
                                "location": "Remote",
                                "isRemote": True,
                                "publishedAt": "2026-11-28",
                                "descriptionPlain": "SOC2 compliance auditing.",
                            },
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

            def fake_text(url: str):
                return '<?xml version="1.0"?><rss><channel><item><title>GreenFlow raises €6M Seed led by Point Nine</title><link>https://sifted.eu/greenflow</link><pubDate>2026-11-28</pubDate></item></channel></rss>'

            res = sync_startups.sync_all_startups(sources, fetch_json=fake_json, fetch_text=fake_text)
            self.assertEqual(res["raw_jobs_scanned"], 3)
            self.assertEqual(len(res["jobs"]), 2)

            spain_jobs = radar_filter.filter_jobs(res["jobs"], geo="Europe", min_santi=3.5)
            self.assertEqual(len(spain_jobs), 1)

            rss_p = tdir / "feed.xml"
            updater.generate_rss_feed(res["jobs"], rss_path=rss_p)
            self.assertIn("Invopop", rss_p.read_text(encoding="utf-8"))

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
