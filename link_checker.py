"""Concurrent URL health checker for Startup Role Radar."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

USER_AGENT = "Mozilla/5.0 (compatible; Startup-Role-Radar-Bot/1.0)"


def probe_url(url: str, timeout: int = 6) -> dict[str, Any]:
    """Return compact HTTP health status while allowing WAF/Cloudflare 403/429."""
    headers = {"User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml,*/*"}
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                code = int(getattr(resp, "status", 200))
                return {"status": "ok" if code < 400 else "broken", "code": code}
        except urllib.error.HTTPError as exc:
            code = int(exc.code)
            if method == "HEAD" and code in (403, 405, 501):
                continue
            if code in (401, 403, 429):
                return {"status": "protected", "code": code}
            if code in (404, 410):
                return {"status": "broken", "code": code}
            return {"status": "unreachable", "code": code}
        except (urllib.error.URLError, TimeoutError, ValueError, OSError):
            if method == "HEAD":
                continue
            return {"status": "unreachable", "code": 0}
    return {"status": "unreachable", "code": 0}


def check_links_health(
    urls_iterable: list[str],
    output_path: Path,
    *,
    timeout: int = 6,
    max_workers: int = 12,
    probe_fn: Any = probe_url,
) -> dict[str, Any]:
    urls = sorted({str(u or "").strip() for u in urls_iterable if str(u or "").strip().startswith(("http://", "https://"))})
    results: dict[str, dict[str, Any]] = {}
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futs = {pool.submit(probe_fn, u, timeout): u for u in urls}
        for fut in as_completed(futs):
            u = futs[fut]
            try:
                results[u] = fut.result()
            except Exception:
                results[u] = {"status": "unreachable", "code": 0}

    counts = Counter(v["status"] for v in results.values())
    report = {
        "checked_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "total_urls": len(urls),
        "summary": {
            "ok": counts.get("ok", 0),
            "protected": counts.get("protected", 0),
            "broken": counts.get("broken", 0),
            "unreachable": counts.get("unreachable", 0),
        },
        "urls": results,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return report
