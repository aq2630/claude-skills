"""Make a new reel project folder from the template.

python new.py <folder> [--theme purple|paper|candy|midnight]
"""
import argparse, shutil, sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "template"

ap = argparse.ArgumentParser()
ap.add_argument("folder")
ap.add_argument("--theme", default="purple", choices=["purple", "paper", "candy", "midnight"])
a = ap.parse_args()

out = Path(a.folder)
if out.exists() and any(out.iterdir()):
    sys.exit(f"{out} already exists and is not empty")
out.mkdir(parents=True, exist_ok=True)
for f in TEMPLATE.iterdir():
    shutil.copy(f, out / f.name)
html = (out / "reel.html").read_text(encoding="utf-8").replace("theme: 'purple'", f"theme: '{a.theme}'")
(out / "reel.html").write_text(html, encoding="utf-8")
print(f"New reel project: {out.resolve()}")
