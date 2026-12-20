"""Render the static portal at desktop/mobile widths and exercise keyboard navigation."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

SITE = Path(__file__).resolve().parents[1] / "site"


def main():
    server = ThreadingHTTPServer(
        ("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=SITE)
    )
    Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            for width, height in ((1280, 900), (390, 844), (320, 700)):
                page = browser.new_page(viewport={"width": width, "height": height})
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.on("response", lambda res: errors.append(f"{res.status} {res.url}") if res.status >= 400 else None)
                page.goto(f"http://127.0.0.1:{server.server_port}/")
                page.evaluate("document.fonts.ready")
                assert page.evaluate("""[...document.fonts].filter(f => f.status === 'loaded').length >= 2""")
                assert page.locator("article").count() == 4
                assert page.evaluate("document.documentElement.scrollWidth === window.innerWidth")
                assert page.evaluate("""document.fonts.check('400 16px "Source Sans 3"') && document.fonts.check('600 16px "Barlow Semi Condensed"')""")
                page.keyboard.press("Tab")
                assert page.locator(":focus").inner_text() == "Skip to content"
                page.keyboard.press("Enter")
                assert page.evaluate("location.hash") == "#main"
                assert not errors, errors
                Path("rendered").mkdir(exist_ok=True)
                page.screenshot(path=f"rendered/nexus-{width}.png", full_page=True)
                print(f"{width}x{height}: render, layout and keyboard checks PASS")
                page.close()
            browser.close()
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
