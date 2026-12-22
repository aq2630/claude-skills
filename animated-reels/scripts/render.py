"""Render a reel project (reel.html) to a 1080x1920 MP4 on your own computer.

python render.py <folder>                 -> <folder>/reel.mp4
python render.py <folder> --still 3.5     -> <folder>/still-3.5.png (check one frame)
python render.py <folder> --fps 30 --out my.mp4

Needs: pip install playwright, ffmpeg on PATH, and Chrome or Edge
(or run once: python -m playwright install chromium).
"""
import argparse, json, math, random, shutil, subprocess, sys, tempfile, wave
from array import array
from pathlib import Path
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument("folder")
ap.add_argument("--still", type=float)
ap.add_argument("--fps", type=int)
ap.add_argument("--out")
ap.add_argument("--sfx-volume", type=float, default=0.35)
a = ap.parse_args()

proj = Path(a.folder).resolve()
html = proj / "reel.html"
if not html.exists():
    sys.exit(f"No reel.html in {proj}")
if not shutil.which("ffmpeg"):
    sys.exit("ffmpeg is not installed or not on PATH")


def launch(p):
    for ch in ("chrome", "msedge", None):
        try:
            return p.chromium.launch(channel=ch) if ch else p.chromium.launch()
        except Exception:
            continue
    sys.exit("No browser found. Install Chrome, or run: python -m playwright install chromium")


# ---------- sound effects, made in code (no files to download) ----------
SR = 44100


def sfx_samples(kind, dur=1.0, rnd=random.Random(7)):
    out = []
    if kind == "pop":
        n = int(SR * 0.09); ph = 0
        for i in range(n):
            t = i / SR; f = 900 - 6000 * t; ph += 2 * math.pi * f / SR
            out.append(0.7 * math.sin(ph) * math.exp(-t * 45))
    elif kind == "click":
        for i in range(int(SR * 0.03)):
            t = i / SR
            out.append((0.5 * (rnd.random() * 2 - 1) + 0.4 * math.sin(2 * math.pi * 2200 * t)) * math.exp(-t * 180))
    elif kind == "whoosh":
        n = int(SR * 0.5); y = 0
        for i in range(n):
            t = i / SR; env = math.sin(math.pi * t / 0.5) ** 2
            k = 0.02 + 0.25 * env
            y += k * ((rnd.random() * 2 - 1) - y)
            out.append(1.6 * y * env)
    elif kind == "ding":
        for i in range(int(SR * 1.0)):
            t = i / SR
            out.append(0.4 * (math.sin(2 * math.pi * 1318.5 * t) + 0.45 * math.sin(2 * math.pi * 2637 * t)) * math.exp(-t * 5))
    elif kind == "thud":
        ph = 0
        for i in range(int(SR * 0.3)):
            t = i / SR; f = 120 - 150 * t; ph += 2 * math.pi * f / SR
            out.append(0.9 * math.sin(ph) * math.exp(-t * 14))
    elif kind == "type":
        total = int(SR * max(0.2, dur)); out = [0.0] * total
        pos = 0
        while pos < total - 1500:
            for i in range(int(SR * 0.012)):
                t = i / SR
                out[pos + i] += 0.35 * (rnd.random() * 2 - 1) * math.exp(-t * 400)
            pos += int(SR * (0.05 + rnd.random() * 0.05))
    return out


def build_sfx(events, duration, path):
    track = array("f", [0.0]) * int(SR * (duration + 1.5))
    for ev in events:
        start = int(ev["t"] * SR)
        for i, v in enumerate(sfx_samples(ev["sfx"], ev.get("dur", 1))):
            if 0 <= start + i < len(track):
                track[start + i] += v
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(array("h", (max(-32767, min(32767, int(v * 32767))) for v in track)).tobytes())


with sync_playwright() as p:
    browser = launch(p)
    page = browser.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
    page.goto(html.as_uri() + "?render=1")
    page.wait_for_function("window.__ready === true", timeout=30000)
    reel = page.evaluate("({fps: (window.REEL||{}).fps, audio: (window.REEL||{}).audio})")

    if a.still is not None:
        page.evaluate(f"__seek({a.still})")
        out = proj / f"still-{a.still}.png"
        page.screenshot(path=str(out))
        print(out)
        browser.close()
        sys.exit()

    fps = a.fps or reel["fps"] or 30
    duration = page.evaluate("__duration()")
    events = page.evaluate("__events()")
    n = int(math.ceil(duration * fps))
    tmp = Path(tempfile.mkdtemp())
    silent = tmp / "video.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(fps),
                            "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                            str(silent)], stdin=subprocess.PIPE)
    for i in range(n):
        page.evaluate(f"__seek({i / fps})")
        enc.stdin.write(page.screenshot(type="jpeg", quality=93))
        if i % fps == 0:
            print(f"\rframe {i}/{n}", end="", flush=True)
    enc.stdin.close(); enc.wait()
    browser.close()
print(f"\rframes done ({n})      ")

# ---------- audio: voice + sound effects ----------
out = Path(a.out) if a.out else proj / "reel.mp4"
cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(silent)]
chains, labels, idx = [], [], 1
if reel.get("audio"):
    cmd += ["-i", str(proj / reel["audio"])]
    chains.append(f"[{idx}:a]highpass=f=80,afftdn=nf=-30,acompressor=threshold=-20dB:ratio=3:attack=8:release=150:makeup=2,"
                  f"loudnorm=I=-15:TP=-2:LRA=7[v]")
    labels.append("[v]"); idx += 1
if events:
    sfx = tmp / "sfx.wav"
    build_sfx(events, duration, sfx)
    cmd += ["-i", str(sfx)]
    chains.append(f"[{idx}:a]volume={a.sfx_volume}[s]")
    labels.append("[s]"); idx += 1
if labels:
    mix = f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0:duration=longest,alimiter=limit=0.89:level=0[a]"
    cmd += ["-filter_complex", ";".join(chains + [mix]), "-map", "0:v", "-map", "[a]",
            "-c:v", "copy", "-c:a", "aac", "-aac_coder", "fast", "-b:a", "192k", "-ar", "48000", "-t", f"{duration:.3f}"]
else:
    cmd += ["-c:v", "copy"]
cmd += ["-movflags", "+faststart", str(out)]
subprocess.run(cmd, check=True, stdin=subprocess.DEVNULL, timeout=300)
shutil.rmtree(tmp, ignore_errors=True)
print(f"Done: {out}  ({duration:.1f}s, {fps} fps)")
