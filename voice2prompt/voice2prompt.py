"""voice2prompt: talk instead of typing your prompts.

Record a voice note with any recorder app, run this script, and the text is
copied to your clipboard, ready to paste into Claude Code, ChatGPT or anything else.
Runs on your own computer with faster-whisper. Free, and offline after the
first model download.

Usage:
    python voice2prompt.py                 # newest recording in your recordings folder
    python voice2prompt.py note.m4a        # a specific file
    python voice2prompt.py --model small   # faster on slow laptops

Needs: Python 3.9+, ffmpeg on PATH, and `pip install faster-whisper`.
"""
import argparse
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path

AUDIO = {".m4a", ".mp3", ".wav", ".flac", ".ogg", ".opus", ".webm", ".aac", ".mp4"}
HOME = Path.home()
# Where common recorder apps save files (Windows Sound Recorder, Ubuntu/GNOME
# Sound Recorder, macOS Voice Memos exports), then the current folder.
SEARCH = [
    HOME / "Documents" / "Sound recordings",
    HOME / "OneDrive" / "Documents" / "Sound recordings",
    HOME / "Recordings",
    HOME / "Music",
    Path.cwd(),
]


def newest_recording():
    files = []
    for folder in SEARCH:
        if folder.is_dir():
            files += [p for p in folder.iterdir() if p.suffix.lower() in AUDIO]
    if not files:
        sys.exit("No recording found. Pass the file path: python voice2prompt.py note.m4a")
    return max(files, key=lambda p: p.stat().st_mtime)


def load_audio(path):
    """Decode any audio file to 16 kHz mono with ffmpeg."""
    import numpy as np

    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg is not installed or not on PATH.")
    raw = subprocess.run(
        ["ffmpeg", "-nostdin", "-loglevel", "error", "-i", str(path),
         "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
        capture_output=True, check=True,
    ).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0


def copy_to_clipboard(text):
    system = platform.system()
    if system == "Windows":
        cmd, data = ["clip"], text.encode("utf-16-le")
    elif system == "Darwin":
        cmd, data = ["pbcopy"], text.encode("utf-8")
    else:
        cmd = next((c for c in (["wl-copy"], ["xclip", "-selection", "clipboard"], ["xsel", "-b", "-i"])
                    if shutil.which(c[0])), None)
        data = text.encode("utf-8")
    if not cmd:
        return False
    subprocess.run(cmd, input=data, check=True)
    return True


def main():
    ap = argparse.ArgumentParser(description="Turn a voice note into a prompt.")
    ap.add_argument("file", nargs="?", help="audio file (default: your newest recording)")
    ap.add_argument("--model", default="medium",
                    help="tiny, base, small, medium (default), large-v3. Bigger = better with accents, slower.")
    ap.add_argument("--lang", default="en", help="spoken language code, e.g. en, ur, hi (default en)")
    ap.add_argument("--device", default="cpu", help="cpu (default) or cuda")
    args = ap.parse_args()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    path = Path(args.file) if args.file else newest_recording()
    if not path.is_file():
        sys.exit(f"File not found: {path}")
    print(f"Listening to: {path.name}")

    from faster_whisper import WhisperModel

    start = time.time()
    model = WhisperModel(args.model, device=args.device,
                         compute_type="int8" if args.device == "cpu" else "float16")
    segments, _ = model.transcribe(load_audio(path), language=args.lang, vad_filter=True)
    text = " ".join(s.text.strip() for s in segments).strip()
    if not text:
        sys.exit("No speech found in that recording.")

    print("\n" + text + "\n")
    copied = copy_to_clipboard(text)
    print(f"{'Copied to clipboard. Paste it into your AI.' if copied else 'Copy the text above.'}"
          f"  ({time.time() - start:.0f}s)")


if __name__ == "__main__":
    main()
