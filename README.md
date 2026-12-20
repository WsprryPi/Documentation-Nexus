# WsprryPi Documentation Nexus

A static directory for the WsprryPi ecosystem. Operator handbooks stay in their owning repositories and on Read the Docs; this portal only links to them.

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

Connect this repository to Cloudflare Pages using the `main` production branch, framework **None**, blank build command, output directory `site`. Attach `docs.wsprrypi.net` using the Pages custom domains interface after the first successful deployment. Keep dependencies local; the portal requires no secrets or database.

## Maintenance

Update the project links in `site/index.html` and the corresponding regression expectations when adding a project. Do not add PCB Designs until its documentation is live. Keep existing per-project version routing intact. For design reference see [WsprryPi-UI DESIGN.md](https://github.com/WsprryPi/WsprryPi-UI/blob/main/DESIGN.md). The pinned vendor files and license notices are documented in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
