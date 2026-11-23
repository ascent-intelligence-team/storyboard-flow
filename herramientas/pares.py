# -*- coding: utf-8 -*-
"""Arma los ANTES / DESPUÉS: cada par en una imagen vertical 1080x1920 (mitad y mitad) y, aparte, las dos sueltas.

  <python de la skill> pares.py <trabajo> [pares.json] [--leyenda "texto"]

pares.json (por defecto <trabajo>/pares.json) = [{"n": "01", "antes": "antes/B01_2.jpg", "despues": "despues/D01_1.jpg"}, ...]
Deja:  <trabajo>/ENTREGA/lado a lado/antes-despues-01.jpg   y   <trabajo>/ENTREGA/sueltas/01-antes.jpg, 01-despues.jpg

La leyenda «Imagen ilustrativa · Los resultados pueden variar» va SIEMPRE en el lado a lado: son imágenes
generadas, no el resultado de un cliente real (ver recetas/antes-despues.md)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

LEYENDA = "Imagen ilustrativa · Los resultados pueden variar"


def fuente(t, negrita=True):
    """Una letra legible en Windows y en Mac; si no hay ninguna, la que trae Pillow al tamaño pedido."""
    nombres = (("arialbd.ttf", "Arial Bold.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "DejaVuSans-Bold.ttf") if negrita else ()) + (
        "arial.ttf", "Arial.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Helvetica.ttc", "DejaVuSans.ttf")
    for n in nombres:
        try:
            return ImageFont.truetype(n, t)
        except OSError:
            continue
    try:
        return ImageFont.load_default(t)
    except TypeError:
        return ImageFont.load_default()


def mitad(ruta):
    im = Image.open(ruta).convert("RGB")
    im = im.resize((max(540, round(im.width * 1920 / im.height)), 1920))
    x = (im.width - 540) // 2
    return im.crop((x, 0, x + 540, 1920))


def cartel(d, f, x, y, t):
    w = d.textlength(t, font=f)
    d.rounded_rectangle((x - w / 2 - 24, y, x + w / 2 + 24, y + 70), 16, fill="white")
    d.text((x - w / 2, y + 10), t, font=f, fill="black")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 1
    leyenda = LEYENDA
    if "--leyenda" in sys.argv:
        leyenda = sys.argv[sys.argv.index("--leyenda") + 1].strip() or LEYENDA
        args = [a for a in args if a != leyenda]
    base = Path(args[0]).resolve()
    pares = comun.leer_json(Path(args[1]) if len(args) > 1 else base / "pares.json", [])
    if not pares:
        print("falta pares.json con la lista de pares (ver la cabecera de este archivo)")
        return 1
    lado, sueltas = base / "ENTREGA" / "lado a lado", base / "ENTREGA" / "sueltas"
    lado.mkdir(parents=True, exist_ok=True)
    sueltas.mkdir(parents=True, exist_ok=True)
    F = fuente(46)
    f2 = fuente(26, negrita=False)
    hechos = 0
    for p in pares:
        n, antes, despues = str(p["n"]), base / p["antes"], base / p["despues"]
        if not antes.is_file() or not despues.is_file():
            print("! par %s: falta %s" % (n, antes if not antes.is_file() else despues))
            continue
        lienzo = Image.new("RGB", (1080, 1920))
        lienzo.paste(mitad(antes), (0, 0))
        lienzo.paste(mitad(despues), (540, 0))
        d = ImageDraw.Draw(lienzo)
        d.line((540, 0, 540, 1920), fill="white", width=4)
        cartel(d, F, 270, 120, "ANTES")
        cartel(d, F, 810, 120, "DESPUÉS")
        d.text((540 - d.textlength(leyenda, font=f2) / 2 + 1, 1861), leyenda, font=f2, fill=(0, 0, 0))
        d.text((540 - d.textlength(leyenda, font=f2) / 2, 1860), leyenda, font=f2, fill=(240, 240, 240))
        lienzo.save(lado / ("antes-despues-%s.jpg" % n), quality=92)
        Image.open(antes).convert("RGB").save(sueltas / ("%s-antes.jpg" % n), quality=95)
        Image.open(despues).convert("RGB").save(sueltas / ("%s-despues.jpg" % n), quality=95)
        hechos += 1
    print("%d pares en %s" % (hechos, base / "ENTREGA"))
    return 0 if hechos == len(pares) else 1


if __name__ == "__main__":
    sys.exit(main())
