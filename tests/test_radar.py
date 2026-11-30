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
    def test_experience_gate_and_personal_scoring(self) -> None:
        profile = matcher.load_profile()

        # 1. Strong match: Founder's Associate in Madrid / Europe
        r_good = {
            "Company": "Invopop",
            "Role/Title": "Founder's Associate — Strategy & Operations",
            "Team Size": "15",
            "Location": "Madrid, Spain",
            "Geo Scope": "EMEA / Europe",
            "One-Liner": "Open-source e-invoicing API",
        }
        ev_good = matcher.evaluate_role_for_candidate(
            r_good,
            desc_plain="0-2 years experience. Help with GTM, pricing, SQL analytics, and AI workflow automation.",
            profile=profile,
        )
        self.assertTrue(ev_good["is_matched"])
        self.assertEqual(ev_good["Personal Track"], "Founder's Assoc & CoS")
        self.assertGreaterEqual(ev_good["Match Score"], 80)
        self.assertIn("Europe Target", ev_good["Geo Fit"])

        # 2. Over-leveled Senior / 6+ years role must be rejected
        r_senior = {
            "Company": "Celonis",
            "Role/Title": "Senior Director of Business Operations",
            "Team Size": "95",
            "Location": "Munich, Germany",
            "Geo Scope": "EMEA / Europe",
        }
        ev_senior = matcher.evaluate_role_for_candidate(
            r_senior,
            desc_plain="Minimum 7+ years of experience leading global operations.",
            profile=profile,
        )
        self.assertFalse(ev_senior["is_matched"])
        self.assertIn("Over-Leveled", ev_senior["Experience Fit"])

        # 3. Pure Rust Kernel Engineer must be rejected even at small startup
        r_kernel = {
            "Company": "Luminal",
            "Role/Title": "Founding Kernel Engineer",
            "Team Size": "7",
            "Location": "San Francisco",
            "Geo Scope": "US Work Auth Only",
        }
        ev_kernel = matcher.evaluate_role_for_candidate(r_kernel, desc_plain="Write CUDA & Rust kernels.", profile=profile)
        self.assertFalse(ev_kernel["is_matched"])

        # 4. Solutions Engineer / Forward Deployed at AI startup should match
        r_sol = {
            "Company": "n8n",
            "Role/Title": "Junior Solutions Engineer",
            "Team Size": "85",
            "Location": "Berlin, Germany (Hybrid)",
            "Geo Scope": "EMEA / Europe",
        }
        ev_sol = matcher.evaluate_role_for_candidate(
            r_sol,
            desc_plain="1-2 years experience. Build AI workflow demos, Python/SQL integrations, and ROI cases.",
            profile=profile,
        )
        self.assertTrue(ev_sol["is_matched"])
        self.assertEqual(ev_sol["Personal Track"], "Solutions & Deployment")
        self.assertIn("AstraZeneca", ev_sol["Matched Projects"])

        # 5. Pure SWE intern, Founding Designer, and German-speaking roles must be excluded
        for bad_title in (
            "Software Engineering Intern",
            "Founding Designer",
            "Associate Technology Consultant (German/French Speaking)",
        ):
            ev_bad = matcher.evaluate_role_for_candidate(
                {"Company": "TestCo", "Role/Title": bad_title, "Team Size": "12", "Location": "Berlin, Germany", "Geo Scope": "EMEA / Europe"},
                desc_plain="0-2 years experience.",
                profile=profile,
            )
            self.assertFalse(ev_bad["is_matched"], f"Expected rejection for {bad_title}")

    def test_mocked_sync_filter_rss_links_and_tailor(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            sources = tdir / "sources.json"
            sources.write_text(
                '{"ashby_boards":[{"slug":"invopop","organization":"Invopop","vc_backers":"Kibo","stage":"Seed","batch":"Seed","team_size":15,"region":"Spain"}],'
                '"greenhouse_boards":[{"slug":"cabify","organization":"Cabify","vc_backers":"Seaya","stage":"Growth","batch":"Madrid","team_size":95,"region":"Spain"}],'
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
                                "descriptionPlain": "0-2 years experience. SQL, AI automation, ROI modeling, €45,000 - €55,000 + equity.",
                            },
                            {
                                "title": "Staff Kernel Engineer",
                                "jobUrl": "https://jobs.ashbyhq.com/invopop/2",
                                "location": "Remote",
                                "isRemote": True,
                                "publishedAt": "2026-11-28",
                                "descriptionPlain": "8+ years Rust systems engineering.",
                            },
                        ]
                    }
                if "greenhouse" in url and "cabify" in url:
                    return {
                        "jobs": [
                            {
                                "title": "Junior Data Analyst",
                                "absolute_url": "https://boards.greenhouse.io/cabify/jobs/2",
                                "location": {"name": "Madrid, Spain"},
                                "updated_at": "2026-11-27",
                                "content": "1+ years experience with Python, SQL, and dashboards.",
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
                                "content": "Early-career MiM/Engineering grad. Supply chain and sustainability.",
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
            self.assertEqual(res["raw_jobs_scanned"], 4)
            # Only the 3 experience-matched roles should survive; Staff Kernel Engineer is filtered out
            self.assertEqual(len(res["jobs"]), 3)
            self.assertEqual(len(res["hn_threads"]), 1)
            self.assertEqual(len(res["funding_news"]), 1)

            spain_jobs = radar_filter.filter_jobs(res["jobs"], geo="Europe")
            self.assertEqual(len(spain_jobs), 2)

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
