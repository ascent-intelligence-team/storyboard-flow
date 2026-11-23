# -*- coding: utf-8 -*-
"""Hoja de contacto con el nombre de cada imagen, para revisar muchas de un vistazo.

  <python de la skill> hoja.py <carpeta_de_imagenes> <salida.jpg> [columnas]
  <python de la skill> hoja.py --ultima <trabajo> [salida.jpg]     solo lo que trajo la última tanda (estado.json)
  <python de la skill> hoja.py --elegidas <trabajo> [salida.jpg]   solo lo elegido en el tablero (seleccion.json)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402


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


def hoja(archivos, salida, cols=0):
    archivos = [Path(a) for a in archivos if Path(a).suffix.lower() in comun.IMAGEN and Path(a).is_file()]
    if not archivos:
        print("no hay imágenes para la hoja")
        return 1
    cols = cols or min(8, max(3, round(len(archivos) ** 0.5 * 1.4)))
    W, A, R = 270, 480, 26
    filas = (len(archivos) + cols - 1) // cols
    lienzo = Image.new("RGB", (cols * W, filas * (A + R)), (8, 8, 9))
    d, f = ImageDraw.Draw(lienzo), fuente(17)
    for i, p in enumerate(archivos):
        x, y = (i % cols) * W, (i // cols) * (A + R)
        try:
            with Image.open(p) as im:
                im = im.convert("RGB")
                im.thumbnail((W - 6, A))
                lienzo.paste(im, (x + (W - im.width) // 2, y + R))
        except OSError:
            pass
        d.text((x + 5, y + 3), p.stem, fill=(243, 241, 236), font=f)
    lienzo.save(salida, quality=86)
    print("%s · %d imágenes" % (salida, len(archivos)))
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] in ("--ultima", "--elegidas"):
        base = Path(a[1]).resolve()
        if a[0] == "--ultima":
            lista = [x for p in comun.leer_json(base / "estado.json").get("prompts", []) for x in p.get("archivos", [])]
        else:
            lista = comun.leer_json(base / "seleccion.json").get("elegidas", [])
        salida = a[2] if len(a) > 2 else str(base / ("_hoja_ultima.jpg" if a[0] == "--ultima" else "_hoja_elegidas.jpg"))
        sys.exit(hoja([base / x for x in lista], salida))
    if len(a) < 2:
        print(__doc__)
        sys.exit(1)
    src = Path(a[0])
    sys.exit(hoja(sorted(p for p in src.iterdir() if not p.name.startswith("_")), a[1], int(a[2]) if len(a) > 2 else 0))
