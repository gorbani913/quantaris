"""Launch an isolated fixture service and exercise the dashboard in a real browser.

No live exchange access or credentials are used. The owned service and browser are
stopped on exit. JSON output records observed results, not general acceptance.
"""

import argparse
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import threading
import time
from urllib.error import URLError
from urllib.request import urlopen

from playwright.sync_api import sync_playwright


def free_port():
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        return listener.getsockname()[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="docs/testing/BROWSER_RESULTS.json")
    parser.add_argument("--screenshot", default=None)
    parser.add_argument("--browser-executable", default=None)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    evidence = {"suite": "local_fixture_browser_smoke", "status": "failed", "checks": []}
    port = free_port()
    base = f"http://127.0.0.1:{port}"
    environment = {
        **os.environ,
        "QUANTARIS_SOURCE": "fixture",
        "QUANTARIS_HOST": "127.0.0.1",
        "QUANTARIS_PORT": str(port),
    }
    console_errors = []
    try:
        with tempfile.TemporaryDirectory(prefix="quantaris-browser-") as temporary:
            environment["QUANTARIS_DB"] = str(Path(temporary) / "market.sqlite3")
            with open(Path(temporary) / "service.log", "w", encoding="utf-8") as log:
                service = subprocess.Popen(
                    [sys.executable, str(Path(__file__).resolve()), "--serve"],
                    cwd=root,
                    env=environment,
                    stdin=subprocess.PIPE,
                    stdout=log,
                    stderr=subprocess.STDOUT,
                )
                try:
                    for _ in range(100):
                        if service.poll() is not None:
                            raise RuntimeError("fixture service stopped before becoming ready")
                        try:
                            with urlopen(base + "/healthz", timeout=1) as response:
                                if response.status == 200:
                                    break
                        except (URLError, TimeoutError):
                            time.sleep(0.1)
                    else:
                        raise RuntimeError("fixture service did not become ready")
                    evidence["checks"].append("isolated fixture service health returned HTTP 200")
                    with sync_playwright() as playwright:
                        executable = args.browser_executable
                        if executable is None:
                            for candidate in (
                                "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
                                "C:/Program Files/Google/Chrome/Application/chrome.exe",
                            ):
                                if Path(candidate).is_file():
                                    executable = candidate
                                    break
                        browser = playwright.chromium.launch(headless=True, executable_path=executable)
                        evidence["browser_version"] = browser.version
                        evidence["browser_executable"] = executable or "playwright Chromium"
                        page = browser.new_page(viewport={"width": 1440, "height": 1100})
                        page.on("pageerror", lambda error: console_errors.append(str(error)))
                        page.on(
                            "console",
                            lambda message: (
                                console_errors.append(message.text) if message.type == "error" else None
                            ),
                        )
                        page.goto(base, wait_until="networkidle")
                        page.get_by_text("SYNTHETIC FIXTURE DATA", exact=True).wait_for()
                        page.locator("#market-rows button").first.wait_for()
                        assert page.locator("#fixture-warning").is_visible()
                        assert page.locator("#market-rows").inner_text().find("BTC-USD") >= 0
                        assert page.locator("#depth-status").inner_text() == "FRESH"
                        assert page.locator("#depth-bids").inner_text().find("60000.00") >= 0
                        assert page.locator(".safety-banner").inner_text().find("MARKET_DATA_ONLY") >= 0
                        evidence["checks"].append(
                            "fixture label, read-only mode, exact bid and fresh book rendered"
                        )
                        with urlopen(base + "/api/v1/catalog", timeout=2) as response:
                            catalog = json.load(response)
                        page.get_by_text("CATALOG LOADED", exact=True).wait_for()
                        assert isinstance(catalog["markets"], list)
                        assert page.locator("#catalog-rows tr").count() <= 50
                        assert page.locator("#catalog-count").inner_text().find("matching markets") >= 0
                        assert page.locator("#metric-active").inner_text() != "—"
                        assert page.locator("#metric-overlaps").inner_text() != "—"
                        assert page.locator("#depth-metrics").inner_text().find("Spread") >= 0
                        evidence["catalog_counts"] = catalog["counts"]
                        evidence["checks"].append(
                            "real fixture catalog API integrated; discovery, subscriptions, overlaps and depth metrics distinct"
                        )
                        page.locator("#view-overlaps").click()
                        assert page.locator("#catalog-count").inner_text().find("shared pairs") >= 0
                        page.locator("#view-catalog").click()
                        for link in page.locator("#fee-grid a").all():
                            assert link.get_attribute("href").startswith("https://")
                            assert link.get_attribute("rel") == "noopener noreferrer"
                        evidence["checks"].append(
                            "overlap view switches and public fee links use safe HTTPS sources"
                        )
                        page.locator("#market-search").fill("DOES-NOT-EXIST")
                        assert page.locator("#market-rows").inner_text().find("No order books match") >= 0
                        page.locator("#market-search").fill("")
                        page.locator("#market-rows button").first.click()
                        evidence["checks"].append("search empty state and market selection work")
                        # Exercise large-catalog pagination using explicitly synthetic
                        # browser fixture data, after validating the real fixture API.
                        synthetic = json.loads(json.dumps(catalog))
                        prototype = synthetic["markets"][0]
                        synthetic["markets"] = [
                            {**prototype, "symbol": f"TEST{i}-USD", "base": f"TEST{i}", "quote": "USD"}
                            for i in range(123)
                        ]
                        synthetic["counts"]["discovered"] = 123
                        page.route(
                            "**/api/v1/catalog",
                            lambda route: route.fulfill(
                                status=200, content_type="application/json", body=json.dumps(synthetic)
                            ),
                        )
                        page.reload(wait_until="networkidle")
                        page.get_by_text("CATALOG LOADED", exact=True).wait_for()
                        assert page.locator("#catalog-rows tr").count() == 50
                        page.locator("#catalog-next").click()
                        assert page.locator("#catalog-page").inner_text() == "Page 2 of 3"
                        page.locator("#catalog-next").click()
                        assert page.locator("#catalog-rows tr").count() == 23
                        page.locator("#catalog-prev").click()
                        evidence["checks"].append(
                            "supplementary synthetic123-market browser fixture remains bounded50 rows per page; pagination works"
                        )
                        page.unroute("**/api/v1/catalog")
                        page.reload(wait_until="networkidle")
                        page.get_by_text("CATALOG LOADED", exact=True).wait_for()
                        page.locator("#market-rows button").first.wait_for()
                        if args.screenshot:
                            screenshot = root / args.screenshot
                            screenshot.parent.mkdir(parents=True, exist_ok=True)
                            page.evaluate("window.scrollTo(0,0)")
                            page.screenshot(path=str(screenshot), full_page=True)
                            evidence["screenshot"] = args.screenshot
                        page.set_viewport_size({"width": 390, "height": 844})
                        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                        evidence["checks"].append("390px mobile viewport has no page horizontal overflow")
                        page.route(
                            "**/api/v1/status",
                            lambda route: route.fulfill(
                                status=503,
                                content_type="application/json",
                                body='{"error":"intentional browser test outage"}',
                            ),
                        )
                        page.locator("#api-error").wait_for(state="visible", timeout=10000)
                        assert page.locator("#depth-status").inner_text() == "STALE"
                        assert page.locator("#metric-throughput").inner_text() == "—"
                        evidence["checks"].append("API outage invalidates freshness and hides throughput")
                        page.unroute("**/api/v1/status")
                        page.locator("#api-error").wait_for(state="hidden", timeout=10000)
                        assert page.locator("#depth-status").inner_text() == "FRESH"
                        evidence["checks"].append("API recovery restores verified fresh snapshot")
                        page.route(
                            "**/api/v1/status",
                            lambda route: route.fulfill(
                                status=200, content_type="application/json", body="null"
                            ),
                        )
                        page.locator("#api-error").wait_for(state="visible", timeout=10000)
                        assert page.locator("#depth-status").inner_text() == "STALE"
                        assert page.locator("#metric-fresh").inner_text() == "0 verified"
                        page.unroute("**/api/v1/status")
                        page.locator("#api-error").wait_for(state="hidden", timeout=10000)
                        assert page.locator("#depth-status").inner_text() == "FRESH"
                        evidence["checks"].append(
                            "malformed HTTP200 status cannot retain fresh books; valid response recovers"
                        )
                        # An intentional HTTP 503 may produce a browser resource error.
                        unexpected = [error for error in console_errors if "503" not in error]
                        evidence["console_errors"] = unexpected
                        assert not unexpected, unexpected
                        evidence["checks"].append("no unexpected browser console or page errors")
                        browser.close()
                    evidence["status"] = "passed"
                finally:
                    # A control pipe allows Uvicorn lifespan cleanup on Windows,
                    # including when a virtualenv launcher owns the child process.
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
        evidence["error"] = f"{type(error).__name__}: {error}"
        raise
    finally:
        output = root / args.output
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(evidence, indent=2))


if __name__ == "__main__":
    if sys.argv[1:] == ["--serve"]:
        import uvicorn
        from quantaris.api import create_app
        from quantaris.config import Settings

        settings = Settings.from_env()
        server = uvicorn.Server(
            uvicorn.Config(create_app(settings), host=settings.host, port=settings.port, access_log=False)
        )

        def request_stop():
            sys.stdin.buffer.read(1)
            server.should_exit = True

        threading.Thread(target=request_stop, daemon=True).start()
        server.run()
    else:
        main()
