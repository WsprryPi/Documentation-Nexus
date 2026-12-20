"""Check portal structure, accessibility basics, local assets and optional live links."""
import argparse
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

SITE = Path(__file__).resolve().parents[1] / "site"
EXPECTED = {
    "https://pidocs.wsprrypi.net/": "WsprryPi documentation",
    "https://github.com/WsprryPi/WsprryPi": "WsprryPi source on GitHub",
    "https://picodocs.wsprrypi.net/": "WsprryPico documentation",
    "https://github.com/WsprryPi/WsprryPico": "WsprryPico source on GitHub",
    "https://rp1docs.wsprrypi.net/": "RP1-GPCLK-DKMS documentation",
    "https://github.com/WsprryPi/RP1-GPCLK-DKMS": "RP1-GPCLK-DKMS source on GitHub",
    "https://insightsdocs.wsprrypi.net/": "Wsprry Insights documentation",
    "https://github.com/WsprryPi/Wsprry-Insights": "Wsprry Insights source on GitHub",
}
VOID = set("area base br col embed hr img input link meta param source track wbr".split())


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack = []
        self.ids = set()
        self.links = {}
        self.assets = []
        self.headings = []
        self.lang = None
        self.main = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag not in VOID:
            self.stack.append(tag)
        if tag == "html":
            self.lang = attrs.get("lang")
        if tag == "main":
            self.main += 1
        if re.fullmatch(r"h[1-6]", tag):
            self.headings.append(int(tag[1]))
        if "id" in attrs:
            assert attrs["id"] not in self.ids, f"Duplicate ID {attrs['id']}"
            self.ids.add(attrs["id"])
        if tag == "a":
            assert attrs.get("href"), "Link missing href"
            self.links[attrs["href"]] = attrs.get("aria-label")
        if tag == "link" and attrs.get("rel") in ("stylesheet", "icon", "apple-touch-icon"):
            self.assets.append(attrs["href"])
        assert tag != "script", "No JavaScript is needed"

    def handle_endtag(self, tag):
        assert self.stack and self.stack[-1] == tag, f"Mismatched closing tag: {tag}"
        self.stack.pop()


def local_exists(href):
    path = SITE / href.lstrip("/")
    assert path.is_file() or (path / "index.html").is_file(), f"Missing asset {href}"


def check_page(path):
    page = Page()
    page.feed(path.read_text())
    page.close()
    assert not page.stack and page.lang == "en" and page.main == 1
    assert page.headings.count(1) == 1 and page.headings[0] == 1
    assert all(b <= a + 1 for a, b in zip(page.headings, page.headings[1:]))
    assert "#main" in page.links and "main" in page.ids
    for href in page.links:
        if href.startswith("#"):
            assert href[1:] in page.ids
        elif href.startswith("/"):
            local_exists(href)
        else:
            assert urlsplit(href).scheme == "https", f"Non-HTTPS link: {href}"
    for asset in page.assets:
        assert asset.startswith("/"), f"External asset {asset}"
        local_exists(asset)
    return page


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--live", action="store_true")
    options = args.parse_args()
    home = check_page(SITE / "index.html")
    check_page(SITE / "404.html")
    assert home.headings == [1, 2, 2, 2, 2]
    assert all(home.links.get(href) == label for href, label in EXPECTED.items())
    assert not any("pcbdocs" in link for link in home.links)
    css = (SITE / "assets/css/site.css").read_text()
    for url in re.findall(r'url\("([^"]+)"\)', css):
        assert (SITE / "assets/css" / url).is_file(), f"Missing CSS asset {url}"
    vendor = (SITE / "assets/vendor/bootswatch-zephyr-5.3.8.min.css").read_text()
    assert "Bootswatch v5.3.8" in vendor and "Bootstrap  v5.3.8" in vendor
    print("Portal structure, labels, local assets and pinned stylesheet: PASS")
    if options.live:
        for url in sorted(h for h in home.links if h.startswith("https://")):
            req = Request(url, headers={"User-Agent": "Documentation-Nexus-LinkCheck/1.0"})
            with urlopen(req, timeout=30) as response:
                assert response.status == 200, url
                assert urlsplit(response.url).hostname == urlsplit(url).hostname, response.url
                assert urlsplit(response.url).scheme == "https", response.url
                print(f"{response.status} {url} -> {response.url}")


if __name__ == "__main__":
    main()
