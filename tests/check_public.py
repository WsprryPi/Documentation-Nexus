"""Public smoke checks using normal DNS and the default trusted TLS context."""
from html.parser import HTMLParser
from pathlib import Path
import re
from time import sleep
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, HTTPRedirectHandler, build_opener

SITE = Path(__file__).resolve().parents[1] / "site"
PORTAL = "https://docs.wsprrypi.net"
PI = "https://pidocs.wsprrypi.net"
LEGACY_PI = "https://wsprry-pi.readthedocs.io"
PICO = "https://picodocs.wsprrypi.net"
OTHER = {
    PICO: "/en/devel/",
    "https://rp1docs.wsprrypi.net": "/en/main/",
    "https://insightsdocs.wsprrypi.net": "/en/latest/",
}


class Redirects(HTTPRedirectHandler):
    def __init__(self):
        self.history = []

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        self.history.append((code, newurl))
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def get(url, host, path=None):
    redirects = Redirects()
    opener = build_opener(redirects)
    req = Request(url, headers={"User-Agent": "Documentation-Nexus-LinkCheck/1.0"})
    with opener.open(req, timeout=20) as response:
        final = urlsplit(response.url)
        assert response.status == 200, url
        assert final.scheme == "https" and final.netloc == urlsplit(host).netloc, response.url
        if path is not None:
            assert final.path == path, f"{url} -> {final.path}, expected {path}"
        body = response.read()
    print(f"200 {url} -> {response.url} ({len(redirects.history)} redirects; TLS verified)", flush=True)
    return response.url, body


class Links(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.hrefs = []
        self.assets = []
        self.text = []
        self.feed(html.decode("utf-8", errors="replace"))

    def handle_data(self, data):
        if data.strip():
            self.text.append(data.strip())

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and attrs.get("href"):
            self.hrefs.append(attrs["href"])
        if tag == "link" and attrs.get("rel") in ("stylesheet", "icon", "apple-touch-icon") and attrs.get("href"):
            self.assets.append(attrs["href"])


def manual(host, path):
    url, body = get(host + path, host, path)
    links = Links(body)
    css = [urljoin(url, href) for href in links.assets]
    local_css = next(h for h in css if urlsplit(h).netloc == urlsplit(host).netloc)
    assert get(local_css, host)[1], local_css
    # A real linked page from the same version, not merely a fragment or search page.
    target = next(
        urljoin(url, href).split("#")[0] for href in links.hrefs
        if urlsplit(urljoin(url, href)).netloc == urlsplit(host).netloc
        and urlsplit(urljoin(url, href)).path.startswith(path)
        and urlsplit(urljoin(url, href)).path not in (path, path + "index.html")
        and urlsplit(urljoin(url, href)).path.endswith((".html", "/"))
        and not urlsplit(urljoin(url, href)).path.endswith(("search.html", "genindex.html"))
    )
    assert get(target, host)[1], target


def check_page(path, filename, *, missing=False):
    url = PORTAL + path
    try:
        _, home = get(url, PORTAL)
    except HTTPError as error:
        if not missing or error.code != 404 or error.url != url:
            raise
        with error:
            home = error.read()
        print(f"404 {url} (TLS verified)", flush=True)
    else:
        assert not missing, f"Expected HTTP 404 for {url}"
    # Cloudflare may inject its own service markup into HTML. Check the actual
    # authored links and copy rather than raw byte equality for the HTML document.
    actual = Links(home)
    expected = Links((SITE / filename).read_bytes())
    assert set(expected.hrefs) <= set(actual.hrefs), "Deployed project links differ from source"
    assert set(expected.text) <= set(actual.text), "Deployed page copy differs from source"
    assert set(expected.assets) <= set(actual.assets), "Deployed assets differ from source"
    return expected.assets


def check_deployment():
    _, robots = get(PORTAL + "/robots.txt", PORTAL)
    assert robots == (SITE / "robots.txt").read_bytes(), "Deployed robots differs from source"
    assets = check_page("/", "index.html") + check_page("/404.html", "404.html")
    check_page("/__nexus-check__/missing.html", "404.html", missing=True)
    for asset in dict.fromkeys(assets):
        _, body = get(urljoin(PORTAL, asset), PORTAL)
        assert body == (SITE / asset.lstrip("/")).read_bytes(), asset


def main():
    # HTML and styles may propagate independently while robots.txt stays unchanged.
    for attempt in range(12):
        try:
            check_deployment()
            break
        except (URLError, AssertionError) as error:
            if attempt == 11:
                raise
            print(f"Deployment check failed ({error}), retrying in 10 seconds", flush=True)
            sleep(10)

    for origin in (PI, LEGACY_PI):
        for source, destination in (
            ("/", "/stable/"), ("/stable/", "/stable/"), ("/latest/", "/latest/"),
            ("/v4.0.0-beta.6/", "/v4.0.0-beta.6/"), ("/en/stable/", "/stable/"),
            ("/en/latest/", "/latest/"),
        ):
            get(origin + source, PI, destination)
    get("http://pidocs.wsprrypi.net/", PI, "/stable/")
    get("http://wsprry-pi.readthedocs.io/", PI, "/stable/")
    for version in ("/stable/", "/latest/", "/v4.0.0-beta.6/"):
        manual(PI, version)

    for host, default in OTHER.items():
        get(host + "/", host, default)
        manual(host, default)
        # Read the original RTD project slug from the responding custom domain.
        req = Request(host + default, headers={"User-Agent": "Documentation-Nexus-LinkCheck/1.0"})
        with build_opener().open(req, timeout=20) as response:
            slug = response.headers.get("X-RTD-Project", "")
        assert re.fullmatch(r"[a-z0-9][a-z0-9-]*", slug), f"No valid RTD project slug for {host}: {slug}"
        legacy = f"https://{slug}.readthedocs.io"
        get(legacy + "/", host, default)
        get(legacy + default, host, default)
    for path in ("/en/devel/", "/en/v1.0.0-rc.4/"):
        get("https://wsprrypico.readthedocs.io" + path, PICO, path)
        get(PICO + path, PICO, path)


if __name__ == "__main__":
    main()
