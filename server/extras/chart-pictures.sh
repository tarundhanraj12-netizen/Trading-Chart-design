#!/bin/bash
# Optional install step for the cloud server kit (24 Dec 2026, CP1): Playwright and headless Chromium for the connector's
# chart pictures (connector/chart_pictures.py). Runs only when MD_EXTRAS in /etc/market-desk/market-desk.env lists
# "chart-pictures"; `mdesk deploy` then runs it as root on every deploy, before the new version is switched in.
#
# Safe to run every time: it installs only what's missing. It installs; it never switches the tool on. After the deploy:
#   sudo -u marketdesk python3 -I /opt/market-desk/current/connector/market_desk_mcp.py --pictures test    one test picture
#   sudo -u marketdesk python3 -I /opt/market-desk/current/connector/market_desk_mcp.py --pictures on      switch it on
set -euo pipefail
R="${MD_RELEASE:?MD_RELEASE is the release folder (mdesk deploy sets it)}"
U="${MD_USER:-marketdesk}"
H="$(getent passwd "$U" | cut -d: -f6)"
[ -n "$H" ] || { echo "chart-pictures: no user $U on this server" >&2; exit 1; }
CD="$H/.market-desk-connector"
V="$CD/pictures-venv"
SETUP="$R/connector/setup_chart_pictures.sh"
[ -f "$SETUP" ] || { echo "chart-pictures: this version has no connector/setup_chart_pictures.sh" >&2; exit 1; }

# 1. root: Python's venv module (Ubuntu ships it separately), and libatomic for Playwright's node driver
#    (Ubuntu 24.04 minimal has no libatomic.so.1, and step 2 already runs the driver)
for pkg in python3-venv libatomic1; do
  if ! dpkg -s "$pkg" >/dev/null 2>&1; then
    echo "chart-pictures: installing $pkg"
    DEBIAN_FRONTEND=noninteractive apt-get install -y -q "$pkg" >/dev/null
  fi
done
# 2. the connector's user: its own Python with Playwright, and headless Chromium, under its home folder
sudo -u "$U" -H env MDC_CONF="$CD" bash "$SETUP" --install
# 3. root: the system libraries Chromium needs, once for each Playwright version
PWV="$("$V/bin/python" -c 'import importlib.metadata as m; print(m.version("playwright"))')"
MARK="$CD/.deps-$PWV"
if [ ! -f "$MARK" ]; then
  echo "chart-pictures: installing Chromium's system libraries for Playwright $PWV"
  DEBIAN_FRONTEND=noninteractive "$V/bin/python" -m playwright install-deps chromium >/dev/null
  sudo -u "$U" touch "$MARK"
fi
echo "chart-pictures: ready ($(sudo -u "$U" python3 -I "$R/connector/market_desk_mcp.py" --pictures status 2>/dev/null || echo 'status unknown'))"
