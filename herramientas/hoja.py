# -*- coding: utf-8 -*-
"""Hoja de contacto con el nombre de cada imagen, para revisar muchas de un vistazo.

  <python de la skill> hoja.py <carpeta_de_imagenes> <salida.jpg> [columnas]
  <python de la skill> hoja.py --ultima <trabajo> [salida.jpg]     solo lo que trajo la última tanda (estado.json)
  <python de la skill> hoja.py --elegidas <trabajo> [salida.jpg]   solo lo elegido en el tablero (seleccion.json)
  <python de la skill> hoja.py --storyboard <trabajo> [salida.jpg] el storyboard APROBADO en orden, numerado y con la
                                                                   frase de cada plano → «STORYBOARD.jpg» (para el editor)

  <python de la skill> hoja.py --comparar <trabajo> [salida.jpg]   la REFERENCIA arriba y lo nuestro abajo, plano por plano
                                                                   → «_comparar.jpg». Mirarla ANTES de mostrar (22-12)

Todas salen EN EL ORDEN DEL STORYBOARD (el «plano» de la tanda), nunca por nombre ni por hora (21-12 Jeis).
La hoja es para que Claude revise: a la persona se le muestra el centro de control, no la hoja."""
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


def frases_de(base):
    """id -> la frase del guion de ese plano («frase» o «guion» en la tanda), para la hoja del storyboard."""
    out = {}
    for f in sorted(Path(base).glob("*.json"), key=lambda p: p.stat().st_mtime):
        d = comun.leer_json(f)
        for p in d.get("prompts", []) if isinstance(d, dict) and isinstance(d.get("prompts"), list) else []:
            if isinstance(p, dict) and (p.get("frase") or p.get("guion")):
                out[str(p.get("id"))] = str(p.get("frase") or p.get("guion"))
    return out


def partir(d, texto, f, ancho, lineas):
    """El texto en renglones que entran en ese ancho (como mucho «lineas», con … si sobra)."""
    out, ren = [], ""
    for pal in texto.split():
        prueba = (ren + " " + pal).strip()
        if d.textlength(prueba, font=f) <= ancho or not ren:
            ren = prueba
        else:
            out.append(ren); ren = pal
    out.append(ren)
    if len(out) > lineas:
        out = out[:lineas]; out[-1] = out[-1][:max(0, len(out[-1]) - 1)] + "…"
    return out


def hoja(archivos, salida, cols=0, base=None, numerar=False):
    archivos = [Path(a) for a in archivos if Path(a).suffix.lower() in comun.IMAGEN and Path(a).is_file()]
    if not archivos:
        print("no hay imágenes para la hoja")
        return 1
    orden, frases = {}, {}
    if base:
        archivos = [Path(a) for a in comun.en_orden(base, archivos)]
        orden = comun.orden_tanda(base)
        frases = frases_de(base) if numerar else {}
    cols = cols or min(8, max(3, round(len(archivos) ** 0.5 * 1.4)))
    W, A, R = 270, 480, 26
    P = 62 if frases else 0   # lugar para la frase debajo de cada imagen
    filas = (len(archivos) + cols - 1) // cols
    lienzo = Image.new("RGB", (cols * W, filas * (A + R + P)), (8, 8, 9))
    d, f, fch = ImageDraw.Draw(lienzo), fuente(17), fuente(14, False)
    for i, p in enumerate(archivos):
        x, y = (i % cols) * W, (i // cols) * (A + R + P)
        try:
            with Image.open(p) as im:
                im = im.convert("RGB")
                im.thumbnail((W - 6, A))
                lienzo.paste(im, (x + (W - im.width) // 2, y + R))
        except OSError:
            pass
        pid = comun.re.sub(r"_\d+$", "", p.stem)
        rotulo = ("%02d · %s" % (i + 1, pid)) if numerar else (("%02d · " % orden[pid] if pid in orden else "") + p.stem)
        d.text((x + 5, y + 3), rotulo, fill=(243, 241, 236), font=f)
        for k, ren in enumerate(partir(d, frases.get(pid, ""), fch, W - 12, 3) if frases.get(pid) else []):
            d.text((x + 6, y + R + A + 4 + k * 18), ren, fill=(200, 198, 190), font=fch)
    lienzo.save(salida, quality=86)
    print("%s · %d imágenes" % (salida, len(archivos)))
    return 0


def comparar(base, salida):
    """Por cada plano de la tanda que tiene cuadro de la referencia: arriba la referencia, abajo nuestras imágenes."""
    planos = {}
    for f in sorted(Path(base).glob("*.json"), key=lambda p: p.stat().st_mtime):
        d = comun.leer_json(f)
        for p in d.get("prompts", []) if isinstance(d, dict) and isinstance(d.get("prompts"), list) else []:
            n = p.get("ref_plano", p.get("plano")) if isinstance(p, dict) else None
            if n is not None:
                planos[str(p.get("id"))] = n

    def de(carpeta, pid):   # las imágenes de ese id; en aprobadas/ llevan el número de orden adelante («03 P3_1.jpg»)
        c = Path(base) / carpeta
        return sorted(x for x in (c.iterdir() if c.is_dir() else []) if x.suffix.lower() in comun.IMAGEN
                      and comun.re.sub(r"_\d+$", "", comun.re.sub(r"^\d+ ", "", x.stem)) == pid)
    orden = comun.orden_tanda(base)
    cols = []
    for pid in sorted(planos, key=lambda i: (orden.get(i, 10 ** 6), i)):
        ref = Path(base) / "frames" / ("plano%s.jpg" % planos[pid])
        mias = (de("aprobadas", pid) or de("sb", pid))[:2]
        if ref.exists() and mias:
            cols.append((pid, planos[pid], ref, mias))
    if not cols:
        print("No hay nada para comparar: hace falta la referencia analizada (frames/planoN.jpg) y el «plano» (o «ref_plano») "
              "de cada prompt en la tanda."); return 1
    W, A, R = 216, 384, 24
    ancho = sum(W * max(1, len(c[3])) for c in cols)
    lienzo = Image.new("RGB", (ancho, R + A + R + A), (8, 8, 9))
    d, f = ImageDraw.Draw(lienzo), fuente(15)
    x = 0
    for pid, n, ref, mias in cols:
        d.text((x + 4, 3), "REFERENCIA · plano %s" % n, fill=(255, 190, 90), font=f)
        d.text((x + 4, R + A + 3), "NUESTRO · %s" % pid, fill=(243, 241, 236), font=f)
        for k, (ruta, y) in enumerate([(ref, R)] + [(m, R + A + R) for m in mias]):
            try:
                with Image.open(ruta) as im:
                    im = im.convert("RGB"); im.thumbnail((W - 6, A))
                    lienzo.paste(im, (x + (0 if k == 0 else (k - 1) * W) + (W - im.width) // 2, y))
            except OSError:
                pass
        x += W * max(1, len(mias))
    lienzo.save(salida, quality=86)
    print("%s · %d planos. Si a simple vista no es la misma toma (encuadre, manos, luz, CUÁNTOS objetos hay), se rehace "
          "antes de mostrar." % (salida, len(cols)))
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == "--comparar":
        base = Path(a[1]).resolve()
        sys.exit(comparar(base, a[2] if len(a) > 2 else str(base / "_comparar.jpg")))
    if len(a) >= 2 and a[0] in ("--ultima", "--elegidas", "--storyboard"):
        base = Path(a[1]).resolve()
        if a[0] == "--ultima":
            lista = [x for p in comun.leer_json(base / "estado.json").get("prompts", []) for x in p.get("archivos", [])]
        elif a[0] == "--storyboard":
            lista = ["aprobadas/" + x.name for x in (base / "aprobadas").glob("*") if not x.name.startswith("_")] \
                if (base / "aprobadas").is_dir() else []
        else:
            lista = comun.leer_json(base / "seleccion.json").get("elegidas", [])
        nombre = {"--ultima": "_hoja_ultima.jpg", "--elegidas": "_hoja_elegidas.jpg", "--storyboard": "STORYBOARD.jpg"}[a[0]]
        salida = a[2] if len(a) > 2 else str(base / nombre)
        sys.exit(hoja([base / x for x in lista], salida, base=base, numerar=a[0] == "--storyboard"))
    if len(a) < 2:
        print(__doc__)
        sys.exit(1)
    src = Path(a[0]).resolve()
    # la carpeta del trabajo es la que tiene las tandas: la de las imágenes o la de arriba
    base = src if list(src.glob("tanda*.json")) else src.parent
    sys.exit(hoja([p for p in src.iterdir() if not p.name.startswith("_")], a[1], int(a[2]) if len(a) > 2 else 0, base=base))
