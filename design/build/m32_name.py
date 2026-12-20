#!/usr/bin/env python3
"""MARKET DESK M32 (DECISIONS T-46): the app calls itself Market Desk everywhere it speaks to Tarun.
- Left over from last week's rename (app icon T-37, Mac app "Market Desk.app"): the window title still read "SFP Journal", and messages
  said "Open the SFP Journal app on your Mac", "the installed SFP Journal app", "Open SFP Journal from your Dock".
- Now: the title is "Market Desk" and those messages name Market Desk. Not changed: the journal folder (~/SFP Journal stays the default,
  so no saved file moves), storage keys, code comments and the frozen journal.html.
Run from the repo root after M31: python3 design/build/m32_name.py
"""
import hashlib, sys

P = 'app/market-desk.html'
BASE = '487d2e8856eadeae3db3b34c627027fc3bd0b8c4698e11c33761d60b2524a453'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK M32' in s: sys.exit('M32 already applied')
if hashlib.sha256(raw).hexdigest() != BASE: sys.exit('base SHA mismatch: found ' + hashlib.sha256(raw).hexdigest())
before = s.count('SFP Journal')
for a, b in [('<title>SFP Journal</title>', '<title>Market Desk</title><!-- MARKET DESK M32 -->'),
             ('the SFP Journal app', 'Market Desk'), ('installed SFP Journal app', 'installed Market Desk app'),
             ('SFP Journal from your Dock', 'Market Desk from your Dock'), ("trader's own SFP Journal app", "trader's own Market Desk app")]:
    if a not in s: sys.exit('not found: ' + a)
    s = s.replace(a, b)
left = [l.strip()[:90] for l in s.splitlines() if 'SFP Journal' in l]
open(P, 'wb').write(s.encode('utf-8'))
print('M32 applied:', hashlib.sha256(s.encode('utf-8')).hexdigest(), '| "SFP Journal" before', before, 'after', s.count('SFP Journal'))
for l in left: print('  kept:', l)
