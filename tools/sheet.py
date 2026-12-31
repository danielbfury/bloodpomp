#!/usr/bin/env python3
"""Contact sheet: tools/sheet.py out.png columns image..."""
import sys
from PIL import Image
out, cols, files = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
w, h = 640, 360
sheet = Image.new("RGB", (w * cols, h * -(-len(files) // cols)))
for i, f in enumerate(files):
    sheet.paste(Image.open(f).convert("RGB").resize((w, h)), (w * (i % cols), h * (i // cols)))
sheet.save(out)
