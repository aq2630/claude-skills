"""Word timings for captions and scene timing. Writes words.js next to the voice file (or to --out).

With a voice recording (needs: pip install faster-whisper, and ffmpeg):
    python words.py voice.mp3 [--model small|medium] [--lang en]
No voice (silent reel, captions timed at a reading pace):
    python words.py --text "Your script here." --out reel-folder/words.js [--wpm 160] [--start 0.4]

Prints each line with its start time, so the scenes can be timed to the words.
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("audio", nargs="?")
ap.add_argument("--text")
ap.add_argument("--out")
ap.add_argument("--model", default="small")
ap.add_argument("--lang", default="en")
ap.add_argument("--wpm", type=float, default=160)
ap.add_argument("--start", type=float, default=0.4)
a = ap.parse_args()
if not a.audio and not a.text:
    sys.exit("Give a voice file, or --text for a silent reel.")

words = []
if a.text:
    t = a.start
    per = 60 / a.wpm
    for w in a.text.split():
        d = per * (0.6 + 0.08 * len(re.sub(r"\W", "", w)))
        words.append({"w": w, "s": round(t, 2), "e": round(t + d, 2)})
        t += d + (0.35 if re.search(r"[.!?]$", w) else 0.12 if w.endswith(",") else 0)
    out = Path(a.out or "words.js")
else:
    import numpy as np
    from faster_whisper import WhisperModel
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", a.audio, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    pcm = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    try:
        model = WhisperModel(a.model, device="cuda", compute_type="float16")
        segs, _ = model.transcribe(pcm, language=a.lang, word_timestamps=True)
        segs = list(segs)
    except Exception:
        model = WhisperModel(a.model, device="cpu", compute_type="int8")
        segs, _ = model.transcribe(pcm, language=a.lang, word_timestamps=True)
        segs = list(segs)
    for s in segs:
        for w in s.words:
            words.append({"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)})
    out = Path(a.out) if a.out else Path(a.audio).with_name("words.js")

out.write_text("window.WORDS = " + json.dumps(words) + ";\n", encoding="utf-8")

# readable list: one line per sentence/phrase with its start time
line, start = [], None
for w in words:
    if start is None:
        start = w["s"]
    line.append(w["w"])
    if re.search(r"[.!?,]$", w["w"]) or len(line) >= 8:
        print(f"[{start:6.2f}] {' '.join(line)}")
        line, start = [], None
if line:
    print(f"[{start:6.2f}] {' '.join(line)}")
print(f"\n{len(words)} words, ends at {words[-1]['e'] if words else 0:.2f}s -> {out}")
