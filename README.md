# Free AI tools

Small tools I built for my own work with Claude Code. Free to use.

| Tool | What it does |
|---|---|
| [animated-reels](animated-reels/) | One idea in, an animated reel out. Claude writes the script, builds every scene in code, times it to your voice and renders the MP4 on your computer. No video AI, no credits. |
| [supabase-security-check](supabase-security-check/) | A Claude Code skill that checks a Supabase app for the leaks AI-built apps keep shipping: tables without RLS, open policies, and the service role key in browser code. |
| [website-prompt](website-prompt/) | One prompt that makes Claude ask you simple questions and then build a one-page website for a small business. With a guide to put it online and a message for your first client. No coding, nothing to install. |
| [voice2prompt](voice2prompt/) | Talk instead of typing your prompts. A voice note becomes text on your clipboard, on your own computer, offline. |

## How to install a skill (no coding needed)

You need [Claude Code](https://claude.com/claude-code). Open it in any folder and paste this one line (change the skill name):

```
Install the skill from https://github.com/aq2630/claude-skills/tree/main/supabase-security-check into ~/.claude/skills, then tell me how to use it.
```

Claude downloads it, puts it in the right place and explains how to use it. Then restart Claude Code.

**Doing it by hand:**
1. Click the green **Code** button on this page → **Download ZIP** → unzip it.
2. Copy the skill folder (for example `supabase-security-check`) into the `.claude/skills` folder in your home folder. Make the folder if it isn't there.
   - Windows: `C:\Users\<you>\.claude\skills\`
   - Mac / Linux: `~/.claude/skills/`
3. Restart Claude Code. Type `/` and you'll see the skill in the list.

Each tool's own page has the details and says who it's **not** for.

I post more like this on X: [@A_Qadir](https://x.com/A_Qadir)
