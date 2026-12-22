---
name: supabase-security-check
description: Check a Supabase app for the data leaks AI-built apps keep shipping - tables without Row Level Security, missing or open policies, and the service_role key exposed to the browser. Use when the user asks to check, audit or review the security of a Supabase / vibe-coded app, or before they launch one.
---

# Supabase security check

Find the 3 holes that let one user see or change another user's data.

## Steps

1. Run the scanner from this skill's folder on the project root:
   `python <this skill's folder>/scripts/check.py .`
   It reads SQL migrations, `.env*` files and client code. It needs no database login.

2. If a Supabase MCP server is connected, also check the live database, because the dashboard can drift from the migrations:
   - `select tablename, rowsecurity from pg_tables where schemaname = 'public';`
   - `select tablename, policyname, cmd, qual, with_check from pg_policies where schemaname = 'public';`
   Read only. Never change the database in this skill.

3. Report to the user in plain words, most serious first:
   - What is wrong, in one line.
   - What an attacker could do (e.g. "anyone with your public key can read every user's drafts").
   - The fix: exact SQL or the code change. Show it; do not apply it until the user says yes.
   For policies, the usual safe pattern is:
   ```sql
   alter table <table> enable row level security;
   create policy "Users manage own rows" on <table>
     for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
   ```

4. Remind the user to do the manual test the scanner can't do: log in as user A, change an ID in the URL or an API call, and confirm the app returns nothing.

## Not covered
Business-logic holes (changing prices before checkout, reusing coupons, faking payments). Those need a server check in the app code. Say so at the end of the report.
