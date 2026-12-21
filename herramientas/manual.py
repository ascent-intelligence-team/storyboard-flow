# -*- coding: utf-8 -*-
"""Modo manual: la persona genera las imágenes a mano en la web y la skill le da todo listo para copiar.

  <py> manual.py prompts <tanda.json> [IDS...]     arma en el centro de control las tarjetas «Imágenes para generar»
                                                   (con IDS: solo esas, sumadas a las que ya había)
  <py> manual.py entrantes <tanda.json>            hoja numerada con lo que la persona bajó a <trabajo>/entrantes/
  <py> manual.py asignar <tanda.json> 1=P3A 2=P4B  mueve cada imagen numerada a <out>/<ID>_<n>.jpg

Las tarjetas van en tarjetas.json y el centro de control las muestra en su propio paso, «1 · Generar en Flow»
(los prompts de video siguen en prompts.json, paso «Videos»). Cada tarjeta muestra las referencias para subir.
"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun  # noqa: E402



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


def cmd_prompts(t, solo=()):
    """Las tarjetas, SIEMPRE en el orden del storyboard (21-12 Jeis). «solo»: arma únicamente esos ids (lo que le faltó
    al automático) y deja como estaban las tarjetas que ya había."""
    t, base, cfg = cargar(t)
    orden = comun.orden_tanda(base)
    lista = sorted(enumerate(cfg["prompts"]), key=lambda x: (orden.get(str(x[1].get("id")), 10 ** 6), x[0]))
    tarjetas = []
    for _, p in lista:
        if solo and p["id"] not in solo:
            continue
        refs = list(p.get("refs", cfg.get("refs", [])))
        donde = p.get("donde", "flow")  # flow | higgsfield (la POLA MADRE con Soul a mano)
        tarjetas.append({"id": p["id"], "titulo": p.get("titulo") or resumen(texto(p)), "text": texto(p), "refs": refs,
                         "donde": donde,
                         "nota": ("Subí: " + " + ".join(Path(r).stem for r in refs)) if refs
                         else ("Higgsfield → Soul, vertical 9:16" if donde == "higgsfield" else "Sin referencias")})
        if refs:
            tarjetas[-1]["imagen"] = refs[0]
    if solo:   # se suman a las que ya estaban (sin repetir ids) y todo queda en orden
        nuevas = {x["id"] for x in tarjetas}
        viejas = [x for g in (comun.leer_json(base / "tarjetas.json", {}).get("grupos") or []) for x in g.get("prompts", [])
                  if isinstance(x, dict) and x.get("id") not in nuevas]
        tarjetas = sorted(viejas + tarjetas, key=lambda x: (orden.get(str(x.get("id")), 10 ** 6), comun.natural(x.get("id"))))
    comun.guardar_json(base / "tarjetas.json", {"titulo": cfg.get("titulo", ""), "grupos": [{"nombre": "Imágenes", "prompts": tarjetas}]})
    # 3.0.4 las ponía dentro de prompts.json (paso «Videos»): se sacan de ahí
    pj = comun.leer_json(base / "prompts.json", {})
    if isinstance(pj, dict) and any(g.get("nombre", "").startswith("1 · Imágenes para generar") for g in pj.get("grupos", [])):
        pj["grupos"] = [g for g in pj["grupos"] if not g.get("nombre", "").startswith("1 · Imágenes para generar")]
        if pj["grupos"]:
            comun.guardar_json(base / "prompts.json", pj)
        else:
            (base / "prompts.json").unlink()
    url = comun.asegurar_tablero(base, cfg.get("titulo", ""))
    print("tarjetas: %d · %s&vista=tarjetas" % (len(tarjetas), url))
    print("la persona pega (Ctrl+V) o arrastra cada imagen en su tarjeta: queda en %s/ y elegida" % cfg.get("out", "sb"))
    return 0


def carpeta_descargas():
    """La carpeta Descargas de la persona (en Windows puede estar movida a otro disco)."""
    import os
    if os.name == "nt":
        try:
            import ctypes
            from ctypes import wintypes
            class GUID(ctypes.Structure):
                _fields_ = [("a", wintypes.DWORD), ("b", wintypes.WORD), ("c", wintypes.WORD), ("d", ctypes.c_ubyte * 8)]
            g = GUID(0x374DE290, 0x123F, 0x4565, (ctypes.c_ubyte * 8)(0x91, 0x64, 0x39, 0xC4, 0x92, 0x5E, 0x46, 0x7B))
            ruta = ctypes.c_wchar_p()
            if ctypes.windll.shell32.SHGetKnownFolderPath(ctypes.byref(g), 0, None, ctypes.byref(ruta)) == 0:
                return Path(ruta.value)
        except Exception:  # noqa: BLE001
            pass
    return Path.home() / "Downloads"


def traer_de_descargas(base):
    """Copia a entrantes/ las imágenes que la persona bajó a Descargas desde que se armaron las tarjetas.
    Así no tiene que mover nada. Lo de Descargas no se toca; lo ya traído no se trae dos veces."""
    import shutil, time as _t
    desde = (base / "tarjetas.json").stat().st_mtime if (base / "tarjetas.json").exists() else _t.time() - 3 * 3600
    reg = base / "entrantes" / "_traidas.json"
    ya = set(comun.leer_json(reg, []))
    nuevas = []
    d = carpeta_descargas()
    for f in sorted(d.glob("*")) if d.is_dir() else []:
        if f.suffix.lower() in comun.IMAGEN and f.stat().st_mtime >= desde - 60 and str(f) not in ya:
            shutil.copy2(f, base / "entrantes" / f.name)
            ya.add(str(f)); nuevas.append(f.name)
    if nuevas:
        comun.guardar_json(reg, sorted(ya))
    return nuevas, d


def lista_entrantes(base):
    return sorted([f for f in (base / "entrantes").glob("*") if f.suffix.lower() in comun.IMAGEN and not f.name.startswith("_")],
                  key=lambda f: f.stat().st_mtime)


def cmd_entrantes(t):
    t, base, cfg = cargar(t)
    (base / "entrantes").mkdir(exist_ok=True)
    nuevas, d = traer_de_descargas(base)
    if nuevas:
        print("traídas de %s: %d" % (d, len(nuevas)))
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
        # En modo manual el editor ya eligió al bajarla: queda elegida (y en aprobadas/) y su tarjeta, hecha.
        try:
            import tablero
            tablero.marcar(base, "%s/%s" % (cfg.get("out", "sb"), dst.name), "elegida", "")
            tablero.marcar_prompt(base, pid, hecho=True, archivo="tarjetas.json")
        except Exception as e:  # noqa: BLE001
            print("  (no pude marcarla como elegida: %s)" % e)
        print("%s → %s (elegida)" % (f.name, dst.name))
    comun.registrar_trabajo(base, cfg.get("titulo", ""))
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == "prompts":
        sys.exit(cmd_prompts(a[1], set(a[2:])))
    if len(a) >= 2 and a[0] == "entrantes":
        sys.exit(cmd_entrantes(a[1]))
    if len(a) >= 3 and a[0] == "asignar":
        sys.exit(cmd_asignar(a[1], a[2:]))
    print(__doc__); sys.exit(5)
