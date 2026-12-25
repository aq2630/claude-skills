# animated-reels

A Claude Code skill that turns **one idea into an animated reel** (9:16, for Instagram, TikTok and YouTube Shorts).

Claude writes the script, builds every scene in code, times the scenes and captions to your voice, adds sound effects, and renders the MP4 **on your own computer**. It's not a video AI, so there are no credits to buy and no watermark.

## What you need
- [Claude Code](https://claude.com/claude-code)
- A computer with Chrome or Edge
- Python and ffmpeg. If you don't have them, Claude shows you the command and asks before it installs anything.

## Install (1 minute)

Open Claude Code and paste this:

```
Install the skill from https://github.com/aq2630/claude-skills/tree/main/animated-reels into ~/.claude/skills, then tell me how to use it.
```

Then restart Claude Code.

**By hand:** download this repo (green **Code** button → **Download ZIP**) and copy the `animated-reels` folder into `.claude/skills` in your home folder:
- Windows: `C:\Users\<you>\.claude\skills\`
- Mac / Linux: `~/.claude/skills/`

## Use

In Claude Code, say something like:

```
Make me a 30 second reel explaining what an API is, for people who don't code.
```

Claude will:
1. ask 2–3 quick questions (your voice or no voice, the look, your @handle),
2. write the script and show it to you,
3. if you use your voice: you record it on your phone and drop the file in the folder,
4. build the scenes, check them, and render `reel.mp4`.

You can also open `reel.html` in your browser for a live preview (space bar = play).

**Looks:** `purple` (dark), `paper` (light, calm), `candy` (bright, for kids), `midnight` (black and gold, film).

**Your own voice is best.** People follow people. With no voice, you get a silent reel with captions, and you add music in the app.

## Who this is not for
- If you need real camera footage, AI avatars or AI-generated video clips: this makes motion graphics (text, icons, diagrams, simple drawings), not filmed scenes.
- If you want one click with no checking: Claude does most of the work, but read the script and watch the result before you post.

Made by [@A_Qadir](https://x.com/A_Qadir) · [@aqadir.dev](https://instagram.com/aqadir.dev). MIT licence.
