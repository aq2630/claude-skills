---
name: animated-reels
description: Make an animated 9:16 explainer reel (Instagram Reels, TikTok, YouTube Shorts) from one idea. Claude writes the script, builds every scene in HTML/CSS/JS, times the scenes and word captions to a voice recording, adds sound effects made in code, and renders an MP4 on the user's own computer. No video AI and no credits. Use when the user wants a reel, short, animated explainer, or motion-graphics video from an idea or script.
---

# Animated reels

One idea in, a finished 1080x1920 MP4 out. Every frame is a web page that is a pure function of time, so a script can render it frame by frame.

The folder this file is in is `SKILL_DIR`. Scripts: `SKILL_DIR/scripts/`. Template: `SKILL_DIR/template/`.

## 0. Check the tools (first time only)

Run `python -c "import playwright"` and `ffmpeg -version`. If something is missing, tell the user what it is and why it is needed, show the command, and **ask before you install anything**:

- `pip install playwright` (it renders with the user's Chrome or Edge; if neither exists, `python -m playwright install chromium`)
- ffmpeg: Windows `winget install Gyan.FFmpeg`, Mac `brew install ffmpeg`, Linux `sudo apt install ffmpeg`
- Only if they will use a voice recording: `pip install faster-whisper`

## 1. Ask (one short message, then go)

- The idea or topic, and who it is for.
- Voice: **their own voice (best)**, or **no voice**: a silent reel with captions; they add music in the app.
- Look: `purple` (dark, purple accent), `paper` (light, calm), `candy` (bright, for kids), `midnight` (black and gold, film).
- Length: 20–45 seconds is the sweet spot.
- Their @handle, if they want it on screen.

If they already gave this, don't ask again.

## 2. Write the script

- **The hook is the first line, under 2 seconds**: a surprising claim, a result, or a question. Never "Hi guys" or "In this video".
- One idea per line. Short sentences, everyday words. 60–110 words for 30–45 s.
- End with one call to action (follow, or "comment WORD").
- Show the script and wait for a yes. If they use their own voice, they now record it, reading the script in a normal voice (a phone voice memo is fine), and save it into the project folder as `voice.mp3`, `.m4a` or `.wav`.

## 3. Make the project and the timings

```
python SKILL_DIR/scripts/new.py <project-folder> --theme purple
python SKILL_DIR/scripts/words.py <project-folder>/voice.m4a          # with voice
python SKILL_DIR/scripts/words.py --text "<script>" --out <project-folder>/words.js   # no voice
```

`words.py` prints every line with its start time. Use those times for the scenes. Fix any misheard word directly in `words.js` (the captions show what is in that file). With a voice, set `audio: 'voice.m4a'` in `REEL` in `reel.html`.

## 4. Build the scenes in `reel.html`

Replace the example scenes. Each `<section class="scene" data-start="S" data-end="E">` is one beat. Scenes run back to back: the next one starts where the last one ends.

**Rules that make it look good:**
- A new scene or a new element **at least every 1.5 s**. Nothing sits still.
- **One visual per spoken line**, on screen the moment the word is said (use the word times).
- Big text is at most 6 words. The voice and captions carry the rest.
- Show, don't write: an icon, a fake chat, a terminal, a counter, a diagram, a drawing.
- Keep key content inside the scene's padding (safe area). App buttons cover the top 200 px, the bottom 440 px and the right 150 px. Captions sit at y 1370.
- The first frame must already show the hook (the first scene has no fade-in).
- Vary the scene transitions, but don't use every kind at once.

**Item animations** (on any element inside a scene; times are seconds after the scene start):

| Attribute | What it does |
|---|---|
| `data-in="fade|rise|drop|left|right|pop|zoom|blur|wipe|type|draw"` | entrance. `type` types the text out; `draw` draws SVG lines |
| `data-at="0.4"` `data-dur="0.5"` | when it starts and how long it takes |
| `data-out="2.5"` | fade it away at 2.5 s |
| `data-loop="float|pulse|spin|drift|shake"` | keeps moving after it lands |
| `data-count="834000" data-from="0" data-cdur="1.2" data-prefix="$" data-suffix="+" data-decimals="0"` | counting number |
| `data-sfx="pop|click|whoosh|ding|thud|type"` | sound effect at the item's `data-at` (or `data-sfx-at`). On a `<section>` it plays at the scene start. Use them on key moments only, not on every item |
| `<canvas width="900" height="900" data-draw="name">` | custom animation: add `name: (ctx, t, w, h) => {...}` to `REEL.draw`. Must be a pure function of `t` (no `Math.random()` without a seed, no stored state) |
| scene `data-tr="fade|slide|up|zoom|cut"` | how the scene comes in |

An animated element's `transform` is set by the engine, so position it with layout (flex, margins, `.abs` + `left/top`), not with `transform`. Wrap it in a `<div>` if you need both.

**Building blocks** in `styles.css`: `.kicker .title .h2 .body .hl .mark .under .num .big-emoji`, `.card .pill .chip .icon .arrow .vs`, `.row .col .grid2`, `.step` (with `<b>1</b>`), `.barbox` + `.bar` (bar charts: set the width), `.term` (`.term-bar` + `.term-body` with `.p .ok .dim`), `.chat` + `.msg.me` / `.msg.bot`, `.cta` + `.kw` (the "comment WORD" card). Inline SVG and emoji are fine. Use the theme colours `var(--accent)`, `var(--ink)`, `var(--muted)`, `var(--card)`, `var(--line)`.

## 5. Check it, then render

```
python SKILL_DIR/scripts/render.py <project-folder> --still 0.1     # look at a frame (PNG)
python SKILL_DIR/scripts/render.py <project-folder>                 # full MP4: <project-folder>/reel.mp4
```

- **Look at 3–4 stills yourself** (the hook frame, a busy scene, the end) before the full render. Check: nothing is cut off, no text under the captions, nothing outside the safe area, readable at phone size.
- The user can also open `reel.html` in a browser to watch a live preview (space = play).
- The render uses their own computer, takes about as long as the reel, and mixes their voice (cleaned and levelled) with the sound effects.

## 6. Hand over

Give the MP4 path, the length, and a ready caption: the hook line, 3 short points, the call to action, and 3–5 hashtags. If they used no voice, remind them to add a sound in the app.
