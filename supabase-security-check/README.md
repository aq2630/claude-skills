# supabase-security-check

A Claude Code skill that checks a Supabase app for the 3 holes that let one user see or change another user's data:

1. Tables created without Row Level Security (RLS).
2. Tables with no policies, or policies open to everyone (`using (true)`).
3. The `service_role` key where the browser can see it: `NEXT_PUBLIC_` / `VITE_` env vars, client components, or a hard-coded key.

It reads your SQL migrations, `.env` files and code. No database login needed. If you have the Supabase MCP connected, Claude also checks the live database (read only).

## Install
Copy this folder into your project:
```
your-app/.claude/skills/supabase-security-check/
```
(or into `~/.claude/skills/` to use it in every project).

## Use
In Claude Code, inside your app:
```
check this app for security issues before I launch
```
Claude runs the scanner, explains each problem in plain words, and shows the fix. It does not change anything until you say yes.

You can also run the scanner alone: `python scripts/check.py path/to/your-app`

## Limits
It's a static scan, not a full audit. It won't catch business-logic holes (changing prices, reusing coupons, faking payments). Always do the manual test too: log in as user A, change an ID in the URL or API call, and make sure you get nothing back.

## Who this is not for
If you don't use Supabase, or your tables were only made in the dashboard with no migrations, the scan can't see them (use the Supabase MCP or the dashboard's security advisor instead).
