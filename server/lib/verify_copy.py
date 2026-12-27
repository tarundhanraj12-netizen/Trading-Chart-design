#!/usr/bin/env python3
"""Checks that a copy of Market Desk's files arrived whole (server kit, 24 Dec 2026). Runs on the Mac (Python 3.9) and on
the server, on a folder that mirrors the home folder (Market Desk/data/..., TradingCharts/..., SFP Journal/...).

    verify_copy.py manifest <root>                  prints a manifest: every file's size and SHA-256, plus counts a
                                                    person can read (trades, weeks, zones, alerts, price rows, candles)
    verify_copy.py check <root> <manifest.json>     compares <root> with a manifest made on the other side; prints the
                                                    counts side by side and exits 1 on any difference
    verify_copy.py fix-paths <journal.json> <mac-home>
                                                    in the SERVER's copy only: settings that name a folder under the Mac's
                                                    home (/Users/<you>/...) are changed to ~/..., so they point at the
                                                    same folder on the server. Prints each change.
Standard Python only.
"""
import hashlib, json, os, sqlite3, sys
from urllib.parse import quote

JOURNAL = os.path.join("Market Desk", "data", "journal-data.json")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def lines(path):
    n = 0
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            n += b.count(b"\n")
    return n


def counts(root):
    c = {}
    j = os.path.join(root, JOURNAL)
    if os.path.isfile(j):
        with open(j, encoding="utf-8") as f:
            store = json.load(f)
        for k in store:
            col = k.split("/", 1)[0] if "/" in k else k
            c["journal: " + col] = c.get("journal: " + col, 0) + 1
    for rel, label in ((os.path.join("TradingCharts", "monitor", "zones.json"), "zones.json: zones"),):
        p = os.path.join(root, rel)
        if os.path.isfile(p):
            try:
                with open(p, encoding="utf-8") as f:
                    z = json.load(f)
                c[label] = len(z.get("zones") or []) if isinstance(z, dict) else len(z)
            except (OSError, ValueError):
                c[label] = "unreadable"
    for dirpath, _, files in os.walk(root):
        for fn in files:
            p = os.path.join(dirpath, fn)
            rel = os.path.relpath(p, root)
            if fn.endswith(".csv") or fn.endswith(".jsonl"):
                c["rows: " + rel] = lines(p)
            elif fn.endswith(".db"):
                try:
                    # immutable=1: these are static copies; without it a WAL database with no -shm can't be opened on the Mac
                    con = sqlite3.connect("file:%s?mode=ro&immutable=1" % quote(os.path.abspath(p)), uri=True)
                    for (t,) in con.execute("select name from sqlite_master where type='table' order by name"):
                        c["rows: %s [%s]" % (rel, t)] = con.execute('select count(*) from "%s"' % t.replace('"', '""')).fetchone()[0]
                    con.close()
                except sqlite3.Error as e:
                    c["rows: " + rel] = "unreadable (%s)" % e
    return c


def manifest(root):
    files = {}
    for dirpath, _, fns in os.walk(root):
        for fn in fns:
            p = os.path.join(dirpath, fn)
            files[os.path.relpath(p, root)] = {"size": os.path.getsize(p), "sha256": sha(p)}
    return {"files": files, "counts": counts(root)}


def check(root, want):
    have = manifest(root)
    bad = 0
    keys = sorted(set(want["counts"]) | set(have["counts"]))
    w = max([len(k) for k in keys] + [10])
    print("%-*s  %12s  %12s" % (w, "", "Mac", "server"))
    for k in keys:
        a, b = want["counts"].get(k, "-"), have["counts"].get(k, "-")
        mark = "" if a == b else "   <-- differs"
        bad += a != b
        print("%-*s  %12s  %12s%s" % (w, k, a, b, mark))
    miss = sorted(set(want["files"]) - set(have["files"]))
    diff = sorted(k for k in want["files"] if k in have["files"] and want["files"][k] != have["files"][k])
    for k in miss:
        print("missing on the server: %s" % k)
    for k in diff:
        print("different on the server: %s" % k)
    bad += len(miss) + len(diff)
    print("\n%d files, %s" % (len(want["files"]), "all identical (size and SHA-256)" if not bad else "%d PROBLEMS" % bad))
    return 0 if not bad else 1


def fix_paths(journal, mac_home):
    mac_home = mac_home.rstrip("/")
    if not mac_home.startswith("/"):
        print("not changed: the Mac home must be an absolute path"); return 1
    with open(journal, encoding="utf-8") as f:
        store = json.load(f)
    s = store.get("settings/app")
    changed = []
    if isinstance(s, dict):
        for k, v in list(s.items()):
            if isinstance(v, str) and (v == mac_home or v.startswith(mac_home + "/")):
                s[k] = "~" + v[len(mac_home):]
                changed.append((k, v, s[k]))
    for k, old, new in changed:
        print("settings/app %s: %s -> %s" % (k, old, new))
    if not changed:
        print("settings: no Mac folder paths to change")
        return 0
    tmp = journal + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(store, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp, journal)
    return 0


def main(a):
    if len(a) == 2 and a[0] == "manifest":
        json.dump(manifest(a[1]), sys.stdout, indent=1, sort_keys=True); print(); return 0
    if len(a) == 3 and a[0] == "check":
        with open(a[2], encoding="utf-8") as f:
            return check(a[1], json.load(f))
    if len(a) == 3 and a[0] == "fix-paths":
        return fix_paths(a[1], a[2])
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
