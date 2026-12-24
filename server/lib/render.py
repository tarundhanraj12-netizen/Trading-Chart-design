#!/usr/bin/env python3
"""Server kit helper: reads and changes /etc/market-desk/market-desk.env and writes the files made from it.

    render.py caddy   <env> <template> <out>   writes the Caddyfile (exit 2 if a hostname is missing or invalid)
    render.py runtime <env> <out>              writes runtime.env for the services (MD_APP_URL, used in alert links)
    render.py get     <env> KEY                prints one value
    render.py set     <env> KEY VALUE          changes one value in place (keeps comments and order, mode 600)
    render.py envargs <env>                    prints KEY=VALUE for every set value, NUL-separated (for env(1))
Standard Python only.
"""
import os, re, sys

HOST = re.compile(r"^(?=.{1,253}$)([a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z][a-z0-9-]{1,62}$")
KEYLINE = re.compile(r"^\s*([A-Z][A-Z0-9_]*)\s*=(.*)$")


def unquote(v):
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "'\"":
        return v[1:-1]
    return v


def read_env(path):
    out = {}
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line.lstrip().startswith("#"):
                    continue
                m = KEYLINE.match(line)
                if m:
                    out[m.group(1)] = unquote(m.group(2))
    except FileNotFoundError:
        pass
    return out


def set_env(path, key, value):
    if not re.fullmatch(r"[A-Z][A-Z0-9_]*", key) or "\n" in value:
        raise ValueError("bad key or value")
    lines, done = [], False
    try:
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
    except FileNotFoundError:
        pass
    for i, line in enumerate(lines):
        m = KEYLINE.match(line)
        if m and m.group(1) == key and not line.lstrip().startswith("#"):
            lines[i] = "%s=%s" % (key, value); done = True
    if not done:
        lines.append("%s=%s" % (key, value))
    tmp = path + ".tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    os.replace(tmp, path)


def host_ok(h):
    return bool(HOST.match(h or ""))


def caddyfile(env, template):
    app, mcp = env.get("MD_APP_HOST", "").lower(), env.get("MD_CONNECTOR_HOST", "").lower()
    bad = [k for k, v in (("MD_APP_HOST", app), ("MD_CONNECTOR_HOST", mcp)) if not host_ok(v)]
    if bad:
        raise ValueError("set %s in /etc/market-desk/market-desk.env (a hostname such as desk.139-59-10-20.sslip.io)" % " and ".join(bad))
    if app == mcp:
        raise ValueError("MD_APP_HOST and MD_CONNECTOR_HOST must be two different names")
    email = env.get("MD_ACME_EMAIL", "").strip()
    if email and not re.fullmatch(r"[^@\s{}]+@[^@\s{}]+\.[^@\s{}]+", email):
        raise ValueError("MD_ACME_EMAIL doesn't look like an email address")
    glob = "{\n\temail %s\n}\n" % email if email else ""
    return template.replace("{{GLOBAL}}", glob).replace("{{MD_APP_HOST}}", app).replace("{{MD_CONNECTOR_HOST}}", mcp)


def write_if_changed(path, text, mode=0o644):
    try:
        with open(path, encoding="utf-8") as f:
            if f.read() == text:
                return False
    except FileNotFoundError:
        pass
    tmp = path + ".tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, mode)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(text)
    os.chmod(tmp, mode)
    os.replace(tmp, path)
    return True


def main(a):
    cmd = a[0] if a else ""
    if cmd == "caddy" and len(a) == 4:
        with open(a[2], encoding="utf-8") as f:
            tpl = f.read()
        try:
            text = caddyfile(read_env(a[1]), tpl)
        except ValueError as e:
            print("Caddyfile not written: %s" % e, file=sys.stderr); return 2
        print("changed" if write_if_changed(a[3], text) else "same"); return 0
    if cmd == "runtime" and len(a) == 3:
        env = read_env(a[1])
        app = env.get("MD_APP_HOST", "").lower()
        text = "# Made by mdesk deploy from market-desk.env. Values the services need that are not secret.\n"
        text += "MD_APP_URL=%s\n" % ("https://%s/" % app if host_ok(app) else "http://127.0.0.1:8765/")
        print("changed" if write_if_changed(a[2], text) else "same"); return 0
    if cmd == "get" and len(a) == 3:
        print(read_env(a[1]).get(a[2], "")); return 0
    if cmd == "envargs" and len(a) == 2:
        sys.stdout.write("".join("%s=%s\0" % kv for kv in read_env(a[1]).items() if kv[1])); return 0
    if cmd == "set" and len(a) == 4:
        set_env(a[1], a[2], a[3]); return 0
    print(__doc__, file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
