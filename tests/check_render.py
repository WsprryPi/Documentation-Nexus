"""Render the static portal at desktop/mobile widths and exercise keyboard navigation."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

SITE = Path(__file__).resolve().parents[1] / "site"


def check_keyboard(page):
    name = "WsprryPi Ecosystem Documentation"
    prefix = "Page not found | " if page.url.endswith("/404.html") else ""
    assert page.title() == prefix + name
    brand = page.locator(".brand")
    assert " ".join(brand.inner_text().split()) == name
    assert brand.get_attribute("href") == "/"
    assert page.get_by_role("link", name=name, exact=True).count() == 1
    assert brand.locator("img").evaluate("""img => img.alt === '' && img.naturalWidth > 0""")
    assert page.locator('link[rel="icon"][href="/favicon.ico"]').count() == 1
    links = page.locator("a")
    for link in links.all():
        page.keyboard.press("Tab")
        assert link.evaluate("""a => a === document.activeElement &&
            getComputedStyle(a).outlineStyle === 'solid' && a.offsetHeight >= 44""")
    for _ in range(links.count() - 1):
        page.keyboard.press("Shift+Tab")
    assert page.locator(":focus").inner_text() == "Skip to content"
    page.keyboard.press("Enter")
    assert page.evaluate("location.hash") == "#main"
    page.keyboard.press("Tab")
    assert page.locator("main a").first.evaluate("a => a === document.activeElement")


def main():
    server = ThreadingHTTPServer(
        ("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=SITE)
    )
    Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            for width, height in ((1280, 900), (768, 1024), (390, 844), (320, 700)):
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
                assert page.locator(".project-actions").evaluate_all("""
                    rows => rows.every(row => row.firstElementChild.offsetTop ===
                        row.lastElementChild.offsetTop)
                """)
                Path("rendered").mkdir(exist_ok=True)
                page.screenshot(path=f"rendered/nexus-{width}.png", full_page=True)
                check_keyboard(page)
                page.goto(f"http://127.0.0.1:{server.server_port}/404.html")
                page.evaluate("document.fonts.ready")
                assert page.evaluate("document.documentElement.scrollWidth === window.innerWidth")
                page.screenshot(path=f"rendered/404-{width}.png", full_page=True)
                check_keyboard(page)
                assert not errors, errors
                print(f"{width}x{height}: render, layout and keyboard checks PASS")
                page.close()
            browser.close()
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
