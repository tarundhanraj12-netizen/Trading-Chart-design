#!/bin/bash
# Opens Market Desk: starts its small server on this Mac (if it isn't running) and opens it in your browser.
D="$(cd "$(dirname "$0")" && pwd)"
URL="http://127.0.0.1:8765/"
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
if ! curl -fs -o /dev/null "$URL"; then
  nohup python3 -I "$D/server.py" >> "$D/data/server.log" 2>&1 &
  for i in 1 2 3 4 5 6 7 8 9 10; do sleep 0.5; curl -fs -o /dev/null "$URL" && break; done
fi
if curl -fs -o /dev/null "$URL"; then
  open "$URL"
  echo "Market Desk is open in your browser. You can close this window; the app keeps running until you restart the Mac."
else
  echo "Market Desk didn't start. The last lines of its log:"; tail -n 5 "$D/data/server.log"
  echo "If it says the port is busy, another program is using port 8765."
fi
