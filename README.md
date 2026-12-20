# WsprryPi Documentation Nexus

[Live documentation nexus](https://docs.wsprrypi.net/). A static directory for the WsprryPi ecosystem. Operator handbooks stay in their owning repositories and on Read the Docs; this portal only links to them.

| Project | Documentation |
| --- | --- |
| WsprryPi | https://pidocs.wsprrypi.net/ |
| WsprryPico | https://picodocs.wsprrypi.net/ |
| RP1-GPCLK-DKMS | https://rp1docs.wsprrypi.net/ |
| Wsprry Insights | https://insightsdocs.wsprrypi.net/ |

## Develop locally

No Node.js, runtime JavaScript, or build process is required. From the repository root:

```sh
python3 -m http.server 8000 --directory site
python3 tests/check_site.py
python3 tests/check_site.py --live
```

Open http://localhost:8000/ for desktop and mobile review. The last command checks live outbound links and may fail if network access is restricted. CI also runs `tests/check_render.py` using Playwright Chromium at desktop and mobile sizes and retains screenshots as artifacts.

## Deploy

The production deployment is the `documentation-nexus` Cloudflare Worker, connected to this repository on `main` via Workers Builds. It serves the static assets from `site/` directly; no application runtime or frontend build is required. Configure the Worker deployment in **Workers & Pages**, and attach `docs.wsprrypi.net` as a Worker Custom Domain (not a Route and not a new DNS zone). Cloudflare manages the DNS record and TLS certificate. The initial deployment reported `https://documentation-nexus.wsprrypi.workers.dev/`; the public canonical address is `https://docs.wsprrypi.net/`. The repository’s `wrangler.jsonc` sets `assets.not_found_handling` to `404-page` so unmatched paths serve `site/404.html` with HTTP 404. Preserve the dashboard's working deployment configuration; no Pages project or independent DNS record is needed. Keep dependencies local; the portal requires no secrets or database.

The production smoke check (`python3 tests/check_public.py`) uses normal DNS and certificate verification to check the deployed portal, local assets, documentation roots and representative versioned paths. It waits briefly for the homepage, 404 document, branded response on a missing path, stylesheets and robots file to match the checked-out source. CI runs this check on main pushes and scheduled/manual executions. Do not treat a blocked local network as a production failure.

## Maintenance

Update the project links in `site/index.html` and the corresponding regression expectations when adding a project. Do not add PCB Designs until its documentation is live. Keep existing per-project version routing intact. For design reference see [WsprryPi-UI DESIGN.md](https://github.com/WsprryPi/WsprryPi-UI/blob/main/DESIGN.md). The pinned vendor files and license notices are documented in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
