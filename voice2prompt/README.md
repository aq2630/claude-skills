# voice2prompt

Talk instead of typing your prompts. Record a voice note, run one command, and the text is on your clipboard, ready to paste into Claude Code, ChatGPT or anything else.

I made this because English is my second language and typing long prompts is slow for me.

- Runs on your own computer with [faster-whisper](https://github.com/SYSTRAN/faster-whisper). Free, offline after the first model download.
- Works with any recorder app (Windows Sound Recorder, Ubuntu Sound Recorder, phone voice notes).
- Windows, macOS and Linux.

## Setup
1. Install Python 3.9+ and [ffmpeg](https://ffmpeg.org/download.html).
2. `pip install faster-whisper`
3. Download `voice2prompt.py`.

## Use
```
python voice2prompt.py                # transcribes your newest recording
python voice2prompt.py note.m4a       # or a specific file
python voice2prompt.py --model small  # faster on slow laptops
python voice2prompt.py --lang ur      # other spoken languages
```
The first run downloads the model (medium is about 1.5 GB). After that it works offline.

## Who this is not for
If you type fast and think best while typing, you don't need it.
