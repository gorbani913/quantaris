"""Bounded real public-data application/browser verification; no private access.

Unlike deterministic browser_smoke.py this requires public exchange reachability.
It reports observed venue states, including blocked venues, without substitutes.
"""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from urllib.error import URLError
from urllib.request import urlopen

from playwright.sync_api import sync_playwright

from browser_smoke import free_port


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--minimum-exchanges", type=int, default=5)
    parser.add_argument("--timeout-seconds", type=int, default=300)
    arguments = parser.parse_args()
    if not 1 <= arguments.minimum_exchanges <= 10 or not 10 <= arguments.timeout_seconds <= 600:
        parser.error("minimum exchanges must be1..10 and timeout10..600 seconds")
    root = Path(__file__).resolve().parents[1]
    report = {"suite": "public_application_dashboard", "status": "failed", "checks": []}
    started = time.monotonic()
    port = free_port()
    base = f"http://127.0.0.1:{port}"
    environment = {
        **os.environ,
        "QUANTARIS_SOURCE": "public",
        "QUANTARIS_HOST": "127.0.0.1",
        "QUANTARIS_PORT": str(port),
    }
    try:
        with tempfile.TemporaryDirectory(prefix="quantaris-public-") as temporary:
            environment["QUANTARIS_DB"] = str(Path(temporary) / "market.sqlite3")
            with open(Path(temporary) / "service.log", "w", encoding="utf-8") as log:
                service = subprocess.Popen(
                    [sys.executable, str(root / "scripts/browser_smoke.py"), "--serve"],
                    cwd=root,
                    env=environment,
                    stdin=subprocess.PIPE,
                    stdout=log,
                    stderr=subprocess.STDOUT,
                )
                try:
                    snapshot = None
                    deadline = time.monotonic() + arguments.timeout_seconds
                    while time.monotonic() < deadline:
                        if service.poll() is not None:
                            raise RuntimeError("public application stopped before verification")
                        try:
                            with urlopen(base + "/api/v1/status", timeout=2) as response:
                                snapshot = json.load(response)
                            fresh = [
                                book for book in snapshot["books"] if book["valid"] and not book["stale"]
                            ]
                            if len({book["exchange"] for book in fresh}) >= arguments.minimum_exchanges:
                                break
                        except (URLError, TimeoutError):
                            pass
                        time.sleep(0.5)
                    if snapshot is None:
                        raise RuntimeError("public application API unavailable")
                    report["source"] = snapshot["source"]
                    report["mode"] = snapshot["mode"]
                    report["live_trading_enabled"] = snapshot["live_trading_enabled"]
                    report["observed_at_ms"] = snapshot["now_ms"]
                    report["exchanges"] = snapshot["exchanges"]
                    report["books"] = snapshot["books"]
                    assert snapshot["source"] == "public"
                    assert snapshot["mode"] == "MARKET_DATA_ONLY"
                    assert snapshot["live_trading_enabled"] is False
                    fresh = [book for book in snapshot["books"] if book["valid"] and not book["stale"]]
                    report["fresh_exchange_count"] = len({book["exchange"] for book in fresh})
                    report["required_fresh_exchanges"] = arguments.minimum_exchanges
                    assert report["fresh_exchange_count"] >= arguments.minimum_exchanges, (
                        "Fewer than the required eligible venues had fresh public books in the bounded interval"
                    )
                    report["checks"].append("full public application ingested fresh normalized order book(s)")
                    assert (
                        next(state for state in snapshot["exchanges"] if state["exchange"] == "bitrue")[
                            "status"
                        ]
                        == "restricted"
                    )
                    report["checks"].append("Bitrue remains restricted with no network adapter enabled")
                    with urlopen(base + "/api/v1/events?limit=10", timeout=2) as response:
                        assert json.load(response)
                    report["checks"].append(
                        "ingested public events persisted and retrievable via read-only API"
                    )
                    errors = []
                    with sync_playwright() as playwright:
                        executable = next(
                            (
                                candidate
                                for candidate in (
                                    "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
                                    "C:/Program Files/Google/Chrome/Application/chrome.exe",
                                )
                                if Path(candidate).is_file()
                            ),
                            None,
                        )
                        browser = playwright.chromium.launch(headless=True, executable_path=executable)
                        try:
                            page = browser.new_page(viewport={"width": 1440, "height": 1100})
                            page.on("pageerror", lambda error: errors.append(str(error)))
                            page.on(
                                "console",
                                lambda message: (
                                    errors.append(message.text) if message.type == "error" else None
                                ),
                            )
                            page.goto(base, wait_until="networkidle")
                            page.get_by_text("PUBLIC MARKET DATA", exact=True).wait_for()
                            page.locator("#market-rows button").first.wait_for()
                            assert not page.locator("#fixture-warning").is_visible()
                            assert "FRESH" in page.locator("#market-rows").inner_text()
                            page.get_by_text("CATALOG LOADED", exact=True).wait_for()
                            with urlopen(base + "/api/v1/catalog", timeout=3) as response:
                                catalog = json.load(response)
                            report["catalog_counts"] = catalog["counts"]
                            report["active_subscriptions"] = catalog["selection"]["active"]
                            assert page.locator("#catalog-rows tr").count() <= 50
                            assert page.locator("#catalog-count").inner_text().find("matching markets") >= 0
                            assert page.locator("#metric-active").inner_text() != "—"
                            assert page.locator("#metric-overlaps").inner_text() != "—"
                            page.locator("#view-overlaps").click()
                            assert "shared pairs" in page.locator("#catalog-count").inner_text()
                            report["checks"].append(
                                "discovered catalog, active subscriptions and quote-separated overlap view render real API data"
                            )
                            report["visible_market_table"] = page.locator("#market-rows").inner_text()
                            report["browser_version"] = browser.version
                            report["checks"].append(
                                "real public books rendered in browser with public label and no fixture banner"
                            )
                            assert not errors, errors
                            report["console_errors"] = errors
                        finally:
                            browser.close()
                    report["status"] = "passed"
                finally:
                    if service.poll() is None:
                        service.stdin.write(b"\n")
                        service.stdin.flush()
                    try:
                        service.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        service.kill()
                        service.wait(timeout=5)
                    finally:
                        service.stdin.close()
    except Exception as error:
        report["error"] = f"{type(error).__name__}: {error}"
        raise
    finally:
        report["duration_seconds"] = round(time.monotonic() - started, 2)
        output = root / "docs/testing/BROWSER_PUBLIC_RESULTS.json"
        output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(
            json.dumps(
                {key: value for key, value in report.items() if key not in {"books", "exchanges"}}, indent=2
            )
        )


if __name__ == "__main__":
    main()
