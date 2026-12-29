#!/bin/bash
# Makes this Mac use the server's Market Desk instead of its own (SV1, 29 Dec 2026). The Mac stays as the backup.
#
#   bash use-server.sh https://desk.<ip>.sslip.io   "Market Desk" (~/Applications) and "Open Market Desk" open the server;
#                                                   then asks, one by one, which background jobs on this Mac to switch off
#   bash use-server.sh --off                        back to the Mac's app; switches on exactly the jobs it switched off
#
# The choice is kept in ~/Market Desk/server-url (install.sh leaves it, so updates keep it). Jobs switched off are listed
# in ~/Market Desk/server-disabled. Your data and the jobs' settings files are left as they are.
set -u
D="$HOME/Market Desk"
CHOICE="$D/server-url"
LIST="$D/server-disabled"
ME="gui/$(id -u)"
AGENTS="$HOME/Library/LaunchAgents"
LAUNCHERS=("$HOME/Applications/Market Desk.app/Contents/MacOS/MarketDesk" "$D/Open Market Desk.command")
usage() { echo "Usage: bash use-server.sh https://desk.<ip>.sslip.io   or   bash use-server.sh --off"; exit 1; }
die() { echo "$*" >&2; exit 1; }

block() {   # the same lines install.sh and Open Market Desk.command carry, for launchers made before they had them
  cat <<'BLOCK'
# server-choice: with an address in server-url (use-server.sh), open the server's app instead of this Mac's
S="$(head -n 1 "$D/server-url" 2>/dev/null)"
case "$S" in https://*)
  case "$0" in *.command) ;; *)
    for B in "Google Chrome" "Microsoft Edge" "Brave Browser"; do
      if open -Ra "$B" 2>/dev/null; then open -na "$B" --args --app="$S" --user-data-dir="$D/data/window" --no-first-run; exit 0; fi
    done ;;
  esac
  open "$S"; exit 0 ;;
esac
# server-choice end
BLOCK
}

teach() {   # $1 a launcher: make it read server-url, if it doesn't yet
  grep -q '^# server-choice:' "$1" && return 0
  grep -q 'URL="http://127.0.0.1:8765/"' "$1" || return 1
  local rc
  block > "$HOME/Market Desk/.launcher.block" || return 1
  awk -v f="$HOME/Market Desk/.launcher.block" \
      '{ print } !done && index($0, "URL=\"http://127.0.0.1:8765/\"") { while ((getline l < f) > 0) print l; done = 1 }' \
      "$1" > "$HOME/Market Desk/.launcher.new" \
    && bash -n "$HOME/Market Desk/.launcher.new" && cat "$HOME/Market Desk/.launcher.new" > "$1"   # cat: stays executable
  rc=$?
  rm -f "$HOME/Market Desk/.launcher.new" "$HOME/Market Desk/.launcher.block"
  return $rc
}

loaded() { launchctl print "$ME/$1" >/dev/null 2>&1; }
disabled() {   # newer macOS says "=> disabled", older "=> true"
  local out; out=$(launchctl print-disabled "$ME" 2>/dev/null)
  case "$out" in *"\"$1\" => disabled"*|*"\"$1\" => true"*) return 0 ;; esac
  return 1
}

ask() {   # $1 question, $2 default (y or n). No answer at all (input closed) is always no.
  local a hint="[y/N]"; [ "$2" = y ] && hint="[Y/n]"
  printf '%s %s ' "$1" "$hint"
  read -r a || { echo; return 1; }
  a=${a:-$2}
  case "$a" in y|Y|yes|Yes|YES) return 0 ;; esac
  return 1
}

switch_off() {   # $1 label, $2 what it is
  local label=$1 what=$2 was=unloaded
  loaded "$label" && was=loaded
  if [ ! -f "$AGENTS/$label.plist" ]; then
    echo "$what ($label): not found on this Mac, skipped."; return 0
  fi
  if disabled "$label" && [ $was = unloaded ]; then
    echo "$what ($label): already off, left as it is."; return 0
  fi
  ask "Stop and switch off $what ($label)?" y || { echo "  left as it is."; return 0; }
  if disabled "$label"; then   # switched off before by something else, but still running: stop it, don't claim it
    launchctl bootout "$ME/$label" 2>/dev/null; echo "  stopped (it was already switched off for the next login)."; return 0
  fi
  launchctl disable "$ME/$label" || { echo "  couldn't switch it off; left as it is."; return 0; }
  grep -q "^$label " "$LIST" 2>/dev/null || echo "$label $was" >> "$LIST"
  [ $was = loaded ] && launchctl bootout "$ME/$label" 2>/dev/null
  if loaded "$label"; then echo "  switched off for the next login, but it is still running: restart the Mac."
  else echo "  stopped and switched off."; fi
}

go_off() {
  local had=0 label was keep="" plist
  [ -f "$CHOICE" ] && had=1
  rm -f "$HOME/Market Desk/server-url"
  if [ $had = 1 ]; then echo "Market Desk on this Mac opens the Mac's own app again."; else echo "This Mac wasn't set to use the server."; fi
  [ -f "$LIST" ] || { echo "No background jobs to switch on."; return 0; }
  while read -r label was <&3; do
    [ -n "$label" ] || continue
    plist="$AGENTS/$label.plist"
    if ! launchctl enable "$ME/$label"; then
      echo "$label: couldn't switch it on; run --off again."; keep="$keep$label $was
"; continue
    fi
    if [ "$was" != loaded ]; then echo "$label: switched on (it wasn't running before, so it starts at the next login)."
    elif loaded "$label"; then echo "$label: running."
    elif [ ! -f "$plist" ]; then echo "$label: not found any more, skipped."
    elif launchctl bootstrap "$ME" "$plist"; then echo "$label: switched on and started."
    else echo "$label: switched on but didn't start; run --off again or restart the Mac."; keep="$keep$label $was
"
    fi
  done 3< "$LIST"
  if [ -n "$keep" ]; then printf '%s' "$keep" > "$LIST"; return 1; fi
  rm -f "$HOME/Market Desk/server-disabled"
}

[ $# = 1 ] || usage
[ "$1" = "--off" ] && { go_off; exit $?; }
URL="${1%/}"
[[ "$URL" =~ ^https://[A-Za-z0-9.-]+(:[0-9]+)?$ ]] || usage
URL="$URL/"
[ -d "$D" ] || die "Market Desk isn't installed here ($D is missing): run the install command first."
curl -s -m 15 -o /dev/null "$URL" || die "Couldn't reach $URL, so nothing was changed. Check the address and your internet."

found=0
for L in "${LAUNCHERS[@]}"; do
  [ -f "$L" ] || { echo "(not found, skipped: $L)"; continue; }
  if teach "$L"; then found=$((found + 1)); else echo "(couldn't change $L: run the install command, then this again)"; fi
done
[ $found -gt 0 ] || die "No Market Desk launcher could be changed, so nothing else was done."
printf '%s\n' "$URL" > "$CHOICE"
echo "Market Desk on this Mac now opens $URL"
echo
echo "Background jobs on this Mac (the server runs its own):"
switch_off com.sfpjournal.livefeed "the live feed"
switch_off com.sfpjournal.zonemonitor "the zone monitor"
switch_off com.sfpjournal.mdconnector "Claude's connector"
switch_off com.sfpjournal.publiclink "the connector's public link"
# the Mac app's own server has no background job: a launcher starts it and it runs until the Mac restarts
if pgrep -f "$D/server.py" >/dev/null 2>&1; then
  if ask "Stop the Mac app's own server now (port 8765)?" n; then pkill -f "$D/server.py" && echo "  stopped."; else echo "  left running."; fi
fi
echo
echo "Done. To go back:  bash use-server.sh --off"
