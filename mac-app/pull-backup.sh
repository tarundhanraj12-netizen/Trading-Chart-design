#!/bin/bash
# Copies the server's newest Market Desk backup to this Mac and checks it (SV1, 29 Dec 2026).
#
#   bash pull-backup.sh root@SERVER_IP                     copy the newest one into ~/Market Desk/server-backups/
#   bash pull-backup.sh root@SERVER_IP --install-daily     do that every day at 23:30 (this Mac's time)
#   bash pull-backup.sh --uninstall-daily                  stop doing it daily (the copies stay)
#
# The server makes one backup a day (`mdesk backup`, 22:00 UTC) of the journal, zones, calendars and Studies. A copy is
# kept only if its size matches the server's and `tar tzf` can list it. The newest 14 are kept. Needs your SSH key.
set -u
umask 077   # the backups hold your journal: readable by you only
D="$HOME/Market Desk"
OUT="$D/server-backups"
REMOTE=/home/marketdesk/backups
KEEP=14
LABEL=com.marketdesk.pull-backup
PL="$HOME/Library/LaunchAgents/$LABEL.plist"
ME="gui/$(id -u)"
usage() { echo "Usage: bash pull-backup.sh root@SERVER_IP [--install-daily]   or   bash pull-backup.sh --uninstall-daily"; exit 1; }
die() { echo "$(date '+%Y-%m-%d %H:%M') $*" >&2; exit 1; }
SSH=(-o ConnectTimeout=20)
[ "${MD_PULL_BATCH:-}" = 1 ] && SSH+=(-o BatchMode=yes)   # the daily job can't type a passphrase

drop_part() { rm -f "$HOME/Market Desk/server-backups/.download.part"; }

pull() {   # $1 user@server
  local line size f name got day part="$OUT/.download.part"
  line=$(ssh "${SSH[@]}" "$1" "f=\$(ls -1 $REMOTE/market-desk-????-??-??.tar.gz 2>/dev/null | sort | tail -n 1); [ -n \"\$f\" ] && echo \"\$(stat -c %s \"\$f\") \$f\"") \
    || die "Couldn't get the list of backups from $1 (SSH failed, or there is no backup yet: run  ssh $1 mdesk backup )."
  size=${line%% *}; f=${line#* }; name=${f##*/}
  [[ "$size" =~ ^[0-9]+$ && "$f" = "$REMOTE/$name" && "$name" =~ ^market-desk-[0-9]{4}-[0-9]{2}-[0-9]{2}\.tar\.gz$ ]] \
    || die "Unexpected answer from the server: $line"
  mkdir -p "$OUT" && chmod 700 "$OUT" || die "Couldn't make $OUT"
  scp -q "${SSH[@]}" "$1:$f" "$part" || { drop_part; die "Copying $name failed."; }
  got=$(wc -c < "$part" | tr -d ' ')
  [ "$got" = "$size" ] || { drop_part; die "$name arrived incomplete ($got of $size bytes), so it was thrown away."; }
  tar tzf "$part" >/dev/null 2>&1 || { drop_part; die "$name is damaged (tar can't list it), so it was thrown away."; }
  mv -f "$part" "$OUT/$name"
  # keep the newest 14 (the names sort by date); only files named like the server's backups are touched
  ls -1 "$OUT" | sed -n 's/^market-desk-\([0-9]\{4\}-[0-9][0-9]-[0-9][0-9]\)\.tar\.gz$/\1/p' | sort -r | tail -n +$((KEEP + 1)) \
    | while read -r day; do rm -f "$HOME/Market Desk/server-backups/market-desk-$day.tar.gz"; done
  echo "$(date '+%Y-%m-%d %H:%M') Copied and checked: $OUT/$name ($size bytes)"
}

xml() { printf '%s' "$1" | sed 's/&/\&amp;/g; s/</\&lt;/g; s/>/\&gt;/g'; }

install_daily() {   # $1 user@server
  local me="$D/pull-backup.sh" log="$OUT/pull-backup.log"
  [ -d "$D" ] || die "$D is missing: run the Market Desk install command first."
  mkdir -p "$OUT" "$HOME/Library/LaunchAgents" && chmod 700 "$OUT"
  if [ ! "$0" -ef "$me" ]; then cp "$0" "$me" || die "Couldn't copy this script to $me"; fi
  cat > "$PL" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key><array><string>/bin/bash</string><string>$(xml "$me")</string><string>$1</string></array>
  <key>EnvironmentVariables</key><dict><key>MD_PULL_BATCH</key><string>1</string></dict>
  <key>StartCalendarInterval</key><dict><key>Hour</key><integer>23</integer><key>Minute</key><integer>30</integer></dict>
  <key>StandardOutPath</key><string>$(xml "$log")</string>
  <key>StandardErrorPath</key><string>$(xml "$log")</string>
</dict></plist>
PLIST
  launchctl bootout "$ME/$LABEL" 2>/dev/null
  launchctl enable "$ME/$LABEL" 2>/dev/null
  launchctl bootstrap "$ME" "$PL" || die "The daily job couldn't be started."
  echo "Installed: every day at 23:30 the newest server backup is copied to $OUT (log: $log)."
  echo "To check the job itself now:  launchctl kickstart $ME/$LABEL   then   tail -n 3 \"$log\""
}

case "${1:-}" in
  --uninstall-daily)
    [ $# = 1 ] || usage
    launchctl bootout "$ME/$LABEL" 2>/dev/null
    if [ -f "$PL" ]; then
      rm -f "$HOME/Library/LaunchAgents/com.marketdesk.pull-backup.plist"
      echo "The daily copy is removed. The backups already copied stay in $OUT."
    else echo "The daily copy wasn't installed."; fi ;;
  *)
    [[ "${1:-}" =~ ^[A-Za-z0-9._][A-Za-z0-9._-]*@[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || usage
    case "${2:-}" in
      "") [ $# = 1 ] || usage; pull "$1" ;;
      --install-daily) [ $# = 2 ] || usage; install_daily "$1" ;;
      *) usage ;;
    esac ;;
esac
