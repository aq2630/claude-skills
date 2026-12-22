"""Supabase security check: finds the data leaks AI-built apps keep shipping.

Static scan of a project folder (no database login needed):
  1. Tables created in SQL migrations without Row Level Security (RLS).
  2. Tables with RLS on but no policies, or policies open to everyone (using (true)).
  3. The service_role key in places the browser can see: NEXT_PUBLIC_/VITE_/EXPO_PUBLIC_
     env vars, client components, or a hard-coded service_role JWT.

Usage: python check.py [project_folder]
Exit code 1 if anything critical is found.
"""
import base64
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

SKIP_DIRS = {"node_modules", ".git", ".next", "dist", "build", ".vercel", ".turbo", "coverage", ".venv", "venv"}
CODE_EXT = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".vue", ".svelte", ".astro"}
PUBLIC_PREFIX = ("NEXT_PUBLIC_", "VITE_", "EXPO_PUBLIC_", "PUBLIC_", "REACT_APP_", "NUXT_PUBLIC_")
ACTIONS = ("select", "insert", "update", "delete")

ID = r'(?:"?[\w]+"?\.)?"?([\w]+)"?'
RE_CREATE = re.compile(r"create\s+table\s+(?:if\s+not\s+exists\s+)?" + ID, re.I)
RE_RLS = re.compile(r"alter\s+table\s+(?:if\s+exists\s+)?(?:only\s+)?" + ID + r"\s+enable\s+row\s+level\s+security", re.I)
RE_POLICY = re.compile(r'create\s+policy\s+(?:"[^"]*"|\w+)\s+on\s+' + ID + r"(.*?);", re.I | re.S)
RE_JWT = re.compile(r"eyJ[\w-]{10,}\.(eyJ[\w-]{10,})\.[\w-]{10,}")
RE_SERVICE_NAME = re.compile(r"\b([A-Z0-9_]*SERVICE_ROLE[A-Z0-9_]*|[A-Z0-9_]*SERVICE_KEY[A-Z0-9_]*)\b")


def files(root):
    for p in root.rglob("*"):
        if p.is_file() and not any(part in SKIP_DIRS for part in p.parts):
            yield p


def read(p):
    try:
        return p.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def strip_sql_comments(sql):
    sql = re.sub(r"/\*.*?\*/", "", sql, flags=re.S)
    return re.sub(r"--[^\n]*", "", sql)


def jwt_role(token_payload):
    try:
        pad = "=" * (-len(token_payload) % 4)
        return json.loads(base64.urlsafe_b64decode(token_payload + pad)).get("role")
    except Exception:
        return None


def is_client_file(p, text):
    s = str(p).replace("\\", "/").lower()
    if any(x in s for x in ("/api/", "/server/", ".server.", "/actions/", "route.ts", "route.js", "middleware.")):
        return False
    if re.search(r"""^\s*['"]use client['"]""", text, re.M):
        return True
    return any(x in s for x in ("/components/", "/hooks/", "/pages/", "/public/", "/client/"))


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    tables, rls = {}, set()
    policies = defaultdict(list)  # table -> [(actions, open_to_all, file)]
    findings = []  # (level, title, detail)

    for p in files(root):
        rel = p.relative_to(root)
        ext = p.suffix.lower()
        text = read(p) if (ext in CODE_EXT | {".sql"} or p.name.startswith(".env")) else ""
        if not text:
            continue

        if ext == ".sql":
            sql = strip_sql_comments(text)
            for m in RE_CREATE.finditer(sql):
                tables.setdefault(m.group(1).lower(), str(rel))
            for m in RE_RLS.finditer(sql):
                rls.add(m.group(1).lower())
            for m in RE_POLICY.finditer(sql):
                body = m.group(2).lower()
                fm = re.search(r"\bfor\s+(all|select|insert|update|delete)\b", body)
                acts = ACTIONS if not fm or fm.group(1) == "all" else (fm.group(1),)
                open_all = bool(re.search(r"(using|with\s+check)\s*\(\s*true\s*\)", body))
                policies[m.group(1).lower()].append((acts, open_all, str(rel)))

        # Service role key exposure
        if p.name.startswith(".env"):
            for line in text.splitlines():
                key = line.split("=", 1)[0].strip()
                if key.startswith(PUBLIC_PREFIX) and RE_SERVICE_NAME.search(key):
                    findings.append(("CRITICAL", "Service role key in a public env var",
                                     f"{rel}: `{key}`. Public env vars are bundled into browser code. "
                                     "Anyone can read it and skip all RLS."))
        for m in RE_JWT.finditer(text):
            if jwt_role(m.group(1)) == "service_role" and not p.name.startswith(".env"):
                findings.append(("CRITICAL", "Hard-coded service_role key",
                                 f"{rel}: a service_role JWT is written in the code. Move it to a "
                                 "server-only env var and rotate the key in the Supabase dashboard."))
        if ext in CODE_EXT and is_client_file(rel, text):
            for m in RE_SERVICE_NAME.finditer(text):
                findings.append(("CRITICAL", "Service role key used in client code",
                                 f"{rel}: uses `{m.group(1)}` in a file that runs in the browser. "
                                 "Use it only in server routes."))
                break

    for t, where in sorted(tables.items()):
        pol = policies.get(t, [])
        if t not in rls:
            findings.append(("CRITICAL", f"Table `{t}` has no RLS",
                             f"Created in {where}, but RLS is never enabled. Anyone with your public "
                             f"anon key can read and change every row.\n   Fix: `alter table {t} enable row level security;` "
                             "then add policies."))
            continue
        if not pol:
            findings.append(("WARN", f"Table `{t}` has RLS but no policies",
                             "Nobody can read or write it from the app. Fine if only your server uses it; "
                             "otherwise add policies."))
            continue
        covered = {a for acts, _, _ in pol for a in acts}
        missing = [a for a in ACTIONS if a not in covered]
        if missing:
            findings.append(("INFO", f"Table `{t}`: no policy for {', '.join(missing)}",
                             "Those actions are blocked for app users. Check that this is what you want."))
        for acts, open_all, where in pol:
            if open_all:
                level = "WARN" if acts == ("select",) else "CRITICAL"
                findings.append((level, f"Table `{t}`: policy open to everyone ({'/'.join(acts)})",
                                 f"{where}: `using (true)` lets any user {'read' if acts == ('select',) else 'change'} "
                                 "every row. Fine for public data only. Usually you want `auth.uid() = user_id`."))

    order = {"CRITICAL": 0, "WARN": 1, "INFO": 2}
    findings = sorted(set(findings), key=lambda f: (order[f[0]], f[1]))
    crit = sum(f[0] == "CRITICAL" for f in findings)

    print(f"# Supabase security check: {root.name}\n")
    print(f"Tables found in SQL: {len(tables)} | with RLS: {len(rls & set(tables))} | "
          f"critical: {crit} | warnings: {sum(f[0] == 'WARN' for f in findings)}\n")
    if not tables:
        print("No `create table` found in .sql files. If your tables were made in the dashboard, "
              "check them there (Database > Tables > RLS), or connect the Supabase MCP.\n")
    for level, title, detail in findings:
        print(f"- **{level}** {title}\n   {detail}\n")
    if not findings:
        print("No problems found by this scan.\n")
    print("This is a static scan, not a full audit. Also test it by hand: log in as user A, "
          "change an ID in the URL or the API call, and make sure you get nothing back.")
    sys.exit(1 if crit else 0)


if __name__ == "__main__":
    main()
