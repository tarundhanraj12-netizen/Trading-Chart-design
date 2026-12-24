# Optional install steps

`mdesk deploy` runs `server/extras/<name>.sh` (as root, from the version being deployed) for each name listed in
`MD_EXTRAS` in `/etc/market-desk/market-desk.env`, space-separated. It is empty by default, so nothing here runs.

Use it for something a feature needs on the server beyond standard Python, for example a headless browser. A step:
- must be safe to run on every deploy (check first, install only what's missing);
- gets the release folder in `MD_RELEASE`;
- stops the deploy if it exits non-zero, before the new version is switched in, so the running version is untouched.
