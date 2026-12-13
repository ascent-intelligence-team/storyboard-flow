# -*- coding: utf-8 -*-
"""Modo manual: la persona genera las imágenes a mano en la web y la skill le da todo listo para copiar.

  <py> manual.py prompts <tanda.json>              arma en la previsualización las tarjetas «Imágenes para generar»
  <py> manual.py entrantes <tanda.json>            hoja numerada con lo que la persona bajó a <trabajo>/entrantes/
  <py> manual.py asignar <tanda.json> 1=P3A 2=P4B  mueve cada imagen numerada a <out>/<ID>_<n>.jpg

Las tarjetas van en un grupo propio de prompts.json (no tocan los grupos de video). Cada tarjeta dice qué
referencias subir, tiene «Copiar imagen» (la referencia principal) y «Copiar prompt».
"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun  # noqa: E402

GRUPO = "1 · Imágenes para generar (a mano en Flow)"


def cargar(tanda):
    tanda = Path(tanda).resolve()
    return tanda, tanda.parent, json.loads(tanda.read_text(encoding="utf-8"))


def texto(p):
    if "text" in p:
        return p["text"]
    return "\n".join("%s: %s" % (k.upper().replace("_", " "), v) for k, v in p.get("json", {}).items())


def resumen(t):
    """Una línea que diga qué pasa en la escena (de POSE LOCK o ESCENA), para la tarjeta."""
    import re
    for clave in ("POSE LOCK", "ESCENA:", "escena", "CUERPO LOCK"):
        m = re.search(re.escape(clave) + r"[^:]*:\s*(.+)", t, re.I)
        if m:
            s = m.group(1).strip()
            return (s[:70] + "…") if len(s) > 70 else s
    return t.strip().split("\n")[0][:70]


def cmd_prompts(t):
    t, base, cfg = cargar(t)
    tarjetas = []
    for p in cfg["prompts"]:
        refs = list(p.get("refs", cfg.get("refs", [])))
        sube = " + ".join(Path(r).name for r in refs) if refs else "sin referencias"
        primera = p.get("titulo") or resumen(texto(p))
        tarjetas.append({"id": p["id"], "titulo": "%s · %s · subí: %s" % (p["id"], primera, sube),
                         "modelo": cfg.get("modelo_manual", "Flow · imagen"),
                         "duracion": 0, "text": texto(p), "nota": "Referencias para subir: " + sube})
        if refs:
            tarjetas[-1]["imagen"] = refs[0]
    ruta = base / "prompts.json"
    pj = comun.leer_json(ruta, {}) or {"titulo": cfg.get("titulo", "") + " · prompts", "grupos": []}
    pj["grupos"] = [g for g in pj.get("grupos", []) if g.get("nombre") != GRUPO]
    pj["grupos"].insert(0, {"nombre": GRUPO, "nota": "En Flow: subí las referencias que dice cada tarjeta, pegá el prompt, "
                            "generá y bajá la imagen a la carpeta «entrantes» del trabajo. Cuando termines, decile «listo» a Claude.",
                            "prompts": tarjetas})
    comun.guardar_json(ruta, pj)
    (base / "entrantes").mkdir(exist_ok=True)
    url = comun.asegurar_tablero(base, cfg.get("titulo", ""))
    print("tarjetas: %d · %s&vista=prompts" % (len(tarjetas), url))
    print("carpeta para bajar las imágenes: %s" % (base / "entrantes"))
    return 0


def lista_entrantes(base):
    return sorted([f for f in (base / "entrantes").glob("*") if f.suffix.lower() in comun.IMAGEN],
                  key=lambda f: f.stat().st_mtime)


def cmd_entrantes(t):
    t, base, cfg = cargar(t)
    fs = lista_entrantes(base)
    if not fs:
        print("No hay imágenes en %s" % (base / "entrantes")); return 1
    from PIL import Image, ImageDraw
    w = 300
    ims = []
    for f in fs:
        im = Image.open(f).convert("RGB"); im = im.resize((w, int(w * im.height / im.width)))
        ims.append(im)
    h = max(i.height for i in ims) + 30
    cols = min(6, len(ims)); filas = (len(ims) + cols - 1) // cols
    hoja = Image.new("RGB", (cols * w, filas * h), "black"); d = ImageDraw.Draw(hoja)
    for k, im in enumerate(ims):
        x, y = (k % cols) * w, (k // cols) * h
        hoja.paste(im, (x, y + 30)); d.text((x + 8, y + 8), "%d · %s" % (k + 1, fs[k].name[:30]), fill="white")
    salida = base / "entrantes" / "_hoja.jpg"; hoja.save(salida, quality=85)
    print("hoja: %s · %d imágenes (mirarla y asignar cada número a su id)" % (salida, len(fs)))
    return 0


def cmd_asignar(t, pares):
    t, base, cfg = cargar(t)
    fs = lista_entrantes(base)
    out = base / cfg.get("out", "sb"); out.mkdir(exist_ok=True)
    from PIL import Image
    for par in pares:
        n, pid = par.split("=", 1)
        f = fs[int(n) - 1]
        k = 1
        while (out / ("%s_%d.jpg" % (pid, k))).exists():
            k += 1
        dst = out / ("%s_%d.jpg" % (pid, k))
        Image.open(f).convert("RGB").save(dst, "JPEG", quality=92)
        f.unlink()
        print("%s → %s" % (f.name, dst.name))
    comun.registrar_trabajo(base, cfg.get("titulo", ""))
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == "prompts":
        sys.exit(cmd_prompts(a[1]))
    if len(a) >= 2 and a[0] == "entrantes":
        sys.exit(cmd_entrantes(a[1]))
    if len(a) >= 3 and a[0] == "asignar":
        sys.exit(cmd_asignar(a[1], a[2:]))
    print(__doc__); sys.exit(5)
