#!/bin/bash
# Market Desk server setup (server kit, 24 Dec 2026). Run once on a new Ubuntu 24.04 server, as root:
#
#   curl -fsSLo setup.sh https://raw.githubusercontent.com/tarundhanraj12-netizen/Trading-Chart-design/main/server/setup.sh
#   bash setup.sh
#
# Safe to run again. It:
#   1) updates Ubuntu, turns on automatic security updates, adds 1 GB of swap
#   2) installs Caddy (https with free certificates), git, rsync and sqlite3
#   3) opens only SSH, http and https in the firewall; switches off password logins if root already logs in with a key
#   4) makes the marketdesk account that runs Market Desk, and /etc/market-desk/market-desk.env
#   5) asks for the two web addresses (free sslip.io names, or your own domain) and the Healthchecks.io link
#   6) deploys the current version (mdesk deploy) and lists what's left: the password and the keys
# It never asks for or stores cTrader, Telegram or Claude keys itself: `mdesk keys ...` does that, on this server only.
set -euo pipefail
REF="${MD_REF:-main}"
REPO_URL="https://github.com/tarundhanraj12-netizen/Trading-Chart-design.git"
ETC=/etc/market-desk
ENVF=$ETC/market-desk.env
U=marketdesk
ask() { local a; read -r -p "$1" a </dev/tty || true; printf '%s' "$a"; }

[ "$(id -u)" -eq 0 ] || { echo "Run this as root (sudo bash setup.sh)."; exit 1; }
. /etc/os-release
[ "${ID:-}" = ubuntu ] && [ "${VERSION_ID:-}" = "24.04" ] || echo "Note: made for Ubuntu 24.04; this is ${PRETTY_NAME:-unknown}. Carrying on."

echo "== 1/6 Ubuntu updates"
export DEBIAN_FRONTEND=noninteractive
apt-get update -q
apt-get -y -q -o Dpkg::Options::=--force-confold upgrade
apt-get -y -q install git python3 rsync sqlite3 ufw unattended-upgrades curl ca-certificates gnupg debian-keyring debian-archive-keyring apt-transport-https
cat > /etc/apt/apt.conf.d/20auto-upgrades <<'EOF'
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
EOF
if [ -z "$(swapon --show)" ]; then
  fallocate -l 1G /swapfile && chmod 600 /swapfile && mkswap /swapfile >/dev/null && swapon /swapfile
  grep -q '^/swapfile ' /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab
  echo "Added 1 GB of swap."
fi

echo "== 2/6 Caddy"
if ! command -v caddy >/dev/null; then
  curl -1sLf https://dl.cloudsmith.io/public/caddy/stable/gpg.key | gpg --dearmor --yes -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
  curl -1sLf https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt > /etc/apt/sources.list.d/caddy-stable.list
  apt-get update -q && apt-get -y -q install caddy
fi
caddy version

echo "== 3/6 Firewall and logins"
ufw allow OpenSSH >/dev/null; ufw allow 80/tcp >/dev/null; ufw allow 443/tcp >/dev/null
ufw --force enable >/dev/null; ufw status | sed -n '1,12p'
if [ -s /root/.ssh/authorized_keys ]; then
  cat > /etc/ssh/sshd_config.d/60-market-desk.conf <<'EOF'
# Market Desk server kit: logins by key only.
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin prohibit-password
EOF
  sshd -t && systemctl reload ssh && echo "SSH: logins by key only (password logins are off)."
else
  echo "SSH: root has no login key, so password logins were left on. Add your key, then run this again to switch them off."
fi

echo "== 4/6 The marketdesk account"
id "$U" >/dev/null 2>&1 || useradd -m -s /bin/bash "$U"
passwd -l "$U" >/dev/null
chmod 750 "/home/$U"
install -d -m 755 $ETC
[ -f "$ENVF" ] || { curl -fsSL "https://raw.githubusercontent.com/tarundhanraj12-netizen/Trading-Chart-design/$REF/server/market-desk.env.example" -o "$ENVF"; }
chmod 600 "$ENVF"
setv() { python3 -I - "$ENVF" "$1" "$2" <<'PY'
import os, re, sys
p, k, v = sys.argv[1:]
lines = open(p, encoding="utf-8").read().splitlines()
for i, l in enumerate(lines):
    if re.match(r"^%s=" % k, l): lines[i] = "%s=%s" % (k, v); break
else: lines.append("%s=%s" % (k, v))
open(p, "w", encoding="utf-8").write("\n".join(lines) + "\n")
PY
}
getv() { sed -n "s/^$1=//p" "$ENVF" | head -1; }
setv MD_BRANCH "$REF"
setv MD_REPO "$REPO_URL"

echo "== 5/6 Web addresses"
IP=$(curl -fs -m 3 http://169.254.169.254/metadata/v1/interfaces/public/0/ipv4/address || curl -fs -m 5 https://api.ipify.org || true)
if [ -z "$(getv MD_APP_HOST)" ] || [ -z "$(getv MD_CONNECTOR_HOST)" ]; then
  echo "This server's IP address: ${IP:-unknown}"
  echo "Two names point at it: one for the app, one for Claude's connector."
  echo "  1) Free, nothing to buy: desk.${IP//./-}.sslip.io and mcp.${IP//./-}.sslip.io"
  echo "  2) Your own domain: type the two names (add an A record for each, pointing at ${IP:-this IP}, first)"
  c=$(ask "Choose 1 or 2 [1]: ")
  if [ "${c:-1}" = 2 ]; then
    setv MD_APP_HOST "$(ask 'App name (e.g. desk.example.com): ')"
    setv MD_CONNECTOR_HOST "$(ask 'Connector name (e.g. mcp.example.com): ')"
  elif [ -n "$IP" ]; then
    setv MD_APP_HOST "desk.${IP//./-}.sslip.io"; setv MD_CONNECTOR_HOST "mcp.${IP//./-}.sslip.io"
  else
    echo "The IP address couldn't be found; set MD_APP_HOST and MD_CONNECTOR_HOST in $ENVF, then run this again."
  fi
fi
echo "App:       https://$(getv MD_APP_HOST)/"
echo "Connector: https://$(getv MD_CONNECTOR_HOST)/mcp"
if [ -z "$(getv HC_PING_URL)" ]; then
  h=$(ask "Healthchecks.io ping URL (https://hc-ping.com/..., or Return to skip for now): ")
  case "$h" in https://hc-ping.com/*|https://hchk.io/*) setv HC_PING_URL "$h" ;; "") ;; *) echo "That isn't a Healthchecks.io ping URL; skipped." ;; esac
fi

echo "== 6/6 Deploy Market Desk"
if [ ! -d /opt/market-desk/repo/.git ]; then git clone --quiet "$REPO_URL" /opt/market-desk/repo; fi
git -C /opt/market-desk/repo fetch --quiet origin
git -C /opt/market-desk/repo checkout --quiet --detach "origin/$REF"
bash /opt/market-desk/repo/server/mdesk deploy --force

cat <<EOF

Market Desk is installed. What's left, in this order (each asks its questions here, and keeps the answers on this server only):
  mdesk password          the password for https://$(getv MD_APP_HOST)/
  mdesk keys feed         your cTrader Open API keys (the live feed)
  mdesk keys alerts       your Telegram bot (zone alerts and the server's health messages)
  mdesk keys claude       the Fire URL and token of your "Market Desk zone alert" Claude task (optional)
  mdesk keys connector    the connector's passcode; its address is https://$(getv MD_CONNECTOR_HOST)
  mdesk doctor            checks this server can reach cTrader, Hyperliquid, Binance, Telegram and the rest
Then copy your files from the Mac with server/copy-from-mac.sh, and run:  mdesk status
EOF
