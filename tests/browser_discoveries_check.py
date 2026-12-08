"""Headless Chromium check for the Q=1000 discoveries panels (not collected by pytest; needs `pip install playwright`).

  python3 tests/browser_discoveries_check.py

Serves the repo, loads research/lab.html once with the live (empty) file and once with
tests/fixtures/discoveries_sample.json routed in, and fails on any console error or wrong panel content.
"""
import functools, http.server, json, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
FIX = (ROOT / "tests" / "fixtures" / "discoveries_sample.json").read_text(encoding="utf-8")


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


def serve():
    h = functools.partial(Quiet, directory=str(ROOT))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def run(page, base, fixture):
    errors = []
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append(str(e)))
    if fixture:
        page.route("**/discoveries/discoveries.json", lambda r: r.fulfill(status=200, content_type="application/json", body=FIX))
    page.goto(base + "/research/lab.html#engine")
    page.wait_for_selector("#disc-dbe")
    return errors


def txt(page, sel): return page.inner_text(sel)


def main():
    srv = serve()
    base = f"http://127.0.0.1:{srv.server_address[1]}"
    fails = []
    def check(c, msg):
        if not c: fails.append(msg)
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)
        # 1) empty live file
        page = b.new_page(); errs = run(page, base, False)
        check("No Q=1000 discoveries logged for DBE yet" in txt(page, "#disc-dbe"), "empty DBE text")
        check("No Q=1000 discoveries logged for DBE-S yet" in txt(page, "#disc-dbes"), "empty DBE-S text")
        check("No significant candidates yet" in txt(page, "#disc-candidates"), "empty candidates text")
        check("No failures logged yet" in txt(page, "#disc-failures"), "empty failures text")
        page.click('[data-tab="ledger"]'); page.wait_for_selector("#disc-ledger")
        check("Nothing logged yet" in txt(page, "#disc-ledger"), "empty ledger card")
        check(not errs, f"console errors (empty): {errs}")
        page.close()
        # 2) fixture
        page = b.new_page(); errs = run(page, base, True)
        dbe, dbes = txt(page, "#disc-dbe"), txt(page, "#disc-dbes")
        check("FIXTURE dbe discovery <b>x</b>" in dbe and page.locator("#disc-dbe b").count() == 0, "DBE entry shown, html escaped")
        check("FIXTURE both-papers discovery" in dbe and "FIXTURE both-papers discovery" in dbes, "both appears in each panel")
        check("FIXTURE dbes test" in dbes and "FIXTURE dbes test" not in dbe, "DBE-S only in DBE-S")
        check("FIXTURE general candidate" not in dbe + dbes, "general not in paper panels")
        check("FIXTURE general candidate" in txt(page, "#disc-candidates"), "general in candidates")
        check("FIXTURE dbes failure" in txt(page, "#disc-failures"), "failure in failures log")
        check("FIXTURE dbes failure" in dbes, "DBE-S failure also in DBE-S panel")
        check(page.locator("#disc-dbe a[href*='OPEN_ISSUES.md']").count() >= 1, "OI link")
        check(page.locator("#disc-dbe details").count() == 2, "expandable details")
        page.click("#disc-dbes details summary >> nth=0")
        check(page.locator("#disc-dbes details[open]").count() == 1, "details opens")
        page.click('[data-dkind="failure"]')
        check("FIXTURE dbes failure" in txt(page, "#disc-dbes") and "FIXTURE dbes test" not in txt(page, "#disc-dbes"), "kind filter")
        check("No failure entries for DBE yet" in txt(page, "#disc-dbe"), "filtered-empty text")
        page.click('[data-dkind="all"]')
        page.click('[data-tab="ledger"]'); page.wait_for_selector("#disc-ledger")
        check("5 logged" in txt(page, "#disc-ledger"), "ledger counts")
        page.click('[data-gotab="engine"]'); page.wait_for_selector("#disc-dbe")
        check(page.url.endswith("#engine"), "ledger link goes to engine")
        for tab in ("mission", "papers", "daily", "engine", "ledger"):
            page.click(f'[data-tab="{tab}"]')
        page.set_viewport_size({"width": 390, "height": 800}); page.click('[data-tab="engine"]')
        check(page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), "no horizontal overflow at 390px")
        check(not errs, f"console errors (fixture): {errs}")
        page.screenshot(path="/tmp/disc_fixture_mobile.png", full_page=False)
        page.close(); b.close()
    srv.shutdown()
    print("FAIL: " + "; ".join(fails) if fails else "OK: all browser checks passed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
