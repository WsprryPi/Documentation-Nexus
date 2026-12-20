# Documentation Nexus repository instructions

- This repository owns the static project directory only. Do not change other repositories, Read the Docs project settings, DNS, release policies, or hosting without explicit authorization.
- Inspect the current branch and working tree; preserve user changes. Keep changes focused; do not commit or push unless requested.
- Follow the WsprryPi ecosystem design language: transmitter slate, neutral surfaces, local Source Sans 3 and Barlow Semi Condensed, Bootstrap/Zephyr, and meaningful rather than decorative state colors.
- Keep the portal static, accessible, dependency-pinned, and free of third-party runtime requests, tracking and secrets. Do not add a build system without a justified need.
- Use `python3 tests/check_site.py` for structural checks, and `python3 tests/check_site.py --live` for live links. Distinguish network limitations from failed URLs.
- Preserve each project's independent documentation hosting and version selection. Do not link unpublished or unconfigured sites.
- Document changes, tests, visual review, limitations, and whether committed/pushed.

## User Interface Work: Impeccable Is Required

Every UI change requires Impeccable, including HTML, CSS, navigation, wording, accessibility, responsive behavior and documentation showing the UI.

1. Read and follow the Impeccable skill before editing. If it is missing or cannot be used, stop before UI changes and report the limitation.
2. Review the existing portal and the sibling WsprryPi/WsprryPi-UI/DESIGN.md conventions. Use Impeccable throughout the work.
3. Run `python3 tests/check_render.py` with Playwright Chromium. Inspect rendered desktop and mobile views, keyboard order, visible focus and skip navigation on affected pages.
4. Address relevant findings, verify the changes and record the review, tests, limitations and reasons for any exceptions. Keep local skill and runtime artifacts out of commits.
