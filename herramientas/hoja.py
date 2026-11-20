# -*- coding: utf-8 -*-
"""Hoja de contacto con el nombre de cada imagen: python hoja.py <carpeta_imgs> <salida.jpg> [columnas=8]"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

src, dst = Path(sys.argv[1]), sys.argv[2]
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 8
fs = sorted(p for p in src.iterdir() if p.suffix.lower() in (".jpg", ".png"))
W, Hh = 240, 427
filas = (len(fs) + cols - 1) // cols
hoja = Image.new("RGB", (cols * W, filas * (Hh + 22)), "black")
d = ImageDraw.Draw(hoja)
try:
    f = ImageFont.truetype("arial.ttf", 16)
except OSError:
    f = ImageFont.load_default()
for i, p in enumerate(fs):
    im = Image.open(p).convert("RGB"); im.thumbnail((W, Hh))
    x, y = (i % cols) * W, (i // cols) * (Hh + 22)
    hoja.paste(im, (x, y + 22)); d.text((x + 4, y + 2), p.stem, fill="white", font=f)
hoja.save(dst, quality=85)
print(dst, len(fs), "imágenes")
