#!/usr/bin/env python3
"""Turn rendered frames into the theme's images. Needs Pillow and pngquant.

Run tools/render_turn.py first.
"""
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
FRAMES = ROOT / "build" / "turn_frames"
OUT = ROOT / "theme" / "sharp"
LOGO_BOX = (580, 140, 1340, 880)   # area the logo sweeps; matches theme.script

if not shutil.which("pngquant"):
    sys.exit("pngquant is not installed: sudo pacman -S pngquant")
count = len(list(FRAMES.glob("progress-*.png")))
if count != 240:
    sys.exit(f"Expected 240 frames in {FRAMES}, found {count}")

for i in range(count):
    frame = Image.open(FRAMES / f"progress-{i + 1}.png").convert("RGB")
    frame.crop(LOGO_BOX).save(OUT / f"frame-{i}.png")
subprocess.run(["pngquant", "--speed", "1", "--nofs", "--force", "--ext", ".png", "256",
                *map(str, sorted(OUT.glob("frame-*.png")))], check=True)

text = Image.open(ROOT / "assets" / "archlinux_text_sharp.png").convert("RGB")
text.resize((460, 125), Image.BOX).save(OUT / "text.png", optimize=True)
