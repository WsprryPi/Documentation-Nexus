# Documentation Nexus repository instructions

- This repository owns the static project directory only. Do not change other repositories, Read the Docs project settings, DNS, release policies, or hosting without explicit authorization.
- Inspect the current branch and working tree; preserve user changes. Keep changes focused; do not commit or push unless requested.
- Follow the WsprryPi ecosystem design language: transmitter slate, neutral surfaces, local Source Sans 3 and Barlow Semi Condensed, Bootstrap/Zephyr, and meaningful rather than decorative state colors.
- Use the Impeccable skill for UI changes when available; record its review and any missing capability. Review rendered desktop and mobile views and keyboard access before publication.
- Keep the portal static, accessible, dependency-pinned, and free of third-party runtime requests, tracking and secrets. Do not add a build system without a justified need.
- Use `python3 tests/check_site.py` for structural checks, and `python3 tests/check_site.py --live` for live links. Distinguish network limitations from failed URLs.
- Preserve each project's independent documentation hosting and version selection. Do not link unpublished or unconfigured sites.
- Document changes, tests, visual review, limitations, and whether committed/pushed.
