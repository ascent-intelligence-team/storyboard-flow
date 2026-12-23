# -*- coding: utf-8 -*-
"""Modo Google Vids (21-12 Jeis). ESCONDIDO: solo se usa cuando la persona dice «vamos con Google Vids».
Los clips se generan en docs.google.com/videos (Animar, Omni, 720p) con la cuenta de Google de la persona, en su
Chrome, manejado por Claude con la extensión. Gasta segundos de Vids, no créditos de Flow. Ver recetas/vids.md.

  <py> vids.py preparar <trabajo> [IDS...]   arma <trabajo>/_vids/ (imágenes 720x1280 + vids.json) desde prompts.json
  <py> vids.py recoger  <trabajo> [--de <carpeta de descargas>]
                                             trae los clips bajados a <trabajo>/videos/<ID>.mp4 y dice cuáles FALTAN
  <py> vids.py estado   <trabajo>            cuáles están y cuáles faltan, sin mover nada
  <py> vids.py invertir <trabajo> <ID>...    da vuelta esos clips (quedan mudos; el original va a videos/_anteriores)

GIRO DEL PRODUCTO (22-12): si el frasco gira, al final inventa otra etiqueta. Se genera AL REVÉS: arranca con la etiqueta
de frente y gira hacia afuera; después el clip se invierte y termina con la etiqueta bien. En prompts.json ese clip
lleva "invertir": true y `recoger` lo da vuelta solo cuando llega.

Códigos: 0 todo bajado · 1 faltan clips (NO cerrar la pestaña de Vids) · 5 mal pedido
Vids NO guarda los clips que no se bajan: la pestaña no se cierra hasta que `recoger` diga TODO BAJADO.
"""
import hashlib, json, re, shutil, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun  # noqa: E402

MIN_SEG, MAX_SEG = 3, 15
CABEZA = re.compile(r"^\s*(ESCENA|B-ROLL|CTA)\b[^\n]*\n+", re.I)


def clave_de(base):
    return "".join(ch for ch in base.name if ch.isalnum())[-10:] + hashlib.md5(str(base).encode()).hexdigest()[:4]


def segundos(p):
    for v in (p.get("duracion"), p.get("segundos")):
        try:
            if v:
                return int(round(float(v)))
        except (TypeError, ValueError):
            pass
    m = re.search(r"(\d+)\s*(?:s\b|seg)", "%s %s" % (p.get("titulo", ""), p.get("text", "")[:300]))
    return int(m.group(1)) if m else 4


def clips_de(base):
    d = comun.leer_json(base / "prompts.json", {})
    out = []
    for g in d.get("grupos", []):
        for p in g.get("prompts", []):
            if p.get("imagen") and p.get("text"):
                out.append(p)
    return out


def preparar(base, solo):
    from PIL import Image
    clips = clips_de(base)
    if not clips:
        print("No hay clips con imagen en %s: primero se arma prompts.json (recetas/prompts-video.md)." % (base / "prompts.json")); return 5
    d = base / "_vids"; d.mkdir(exist_ok=True)
    previo = comun.leer_json(d / "vids.json", {})
    datos = {"clave": clave_de(base), "orden": [], "clips": dict(previo.get("clips", {})) if solo else {}}
    subir, total, mal = [], 0, []
    for p in clips:
        cid = str(p["id"])
        if solo and cid not in solo:
            if cid in datos["clips"]:
                datos["orden"].append(cid)
            continue
        img = base / p["imagen"]
        if not img.exists():
            mal.append("%s: no existe %s" % (cid, p["imagen"])); continue
        seg = max(MIN_SEG, min(MAX_SEG, segundos(p)))
        im = Image.open(img).convert("RGB")
        w, h = im.size
        if abs(w / h - 9 / 16) > 0.01:   # se recorta al centro a 9:16: Vids anima lo que recibe
            nw, nh = (int(h * 9 / 16), h) if w / h > 9 / 16 else (w, int(w * 16 / 9))
            x, y = (w - nw) // 2, (h - nh) // 2
            im = im.crop((x, y, x + nw, y + nh))
        nombre = re.sub(r"[^\w.-]", "_", cid) + ".jpg"
        im.resize((720, 1280), Image.LANCZOS).save(d / nombre, quality=92)
        texto = "ESCENA %s\n\n%s" % (cid, CABEZA.sub("", p["text"], count=1).strip())
        datos["clips"][cid] = {"img": nombre, "seg": seg, "texto": texto}
        if p.get("invertir"):
            datos["clips"][cid]["invertir"] = True
        datos["orden"].append(cid)
        subir.append(str((d / nombre).resolve())); total += seg
    import ritmo
    mal += ["%s: %s" % x for x in ritmo.revisar(base, solo or None)]
    if mal:
        print("ARREGLAR antes de seguir (los clips hablados van fluidos, ritmo de TikTok; si el guion pide hablar despacio "
              "en uno, ponerle \"ritmo\": \"lento\" en prompts.json):\n  " + "\n  ".join(mal)); return 5
    (d / "vids.json").write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
    (base / "videos").mkdir(exist_ok=True)
    print("LISTO PARA VIDS: %d clip%s · gastan unos %d s de Vids (mirar ANTES los segundos que le quedan a la cuenta)."
          % (len(subir), "" if len(subir) == 1 else "s", total))
    print("Ayudante para pegar en la pestaña de Vids: %s" % (Path(__file__).resolve().parent / "vids.js"))
    print("ARCHIVOS para subir al cargador (file_upload, de a 25 como mucho):")
    print(json.dumps([str((d / "vids.json").resolve())] + subir, ensure_ascii=False))
    return 0


def invertir(vid, cid):
    """Da vuelta el clip (sin audio). El original queda en videos/_anteriores/<ID>_original.mp4."""
    import subprocess, revisar_clips
    f = vid / ("%s.mp4" % re.sub(r"[^\w.-]", "_", cid))
    if not f.exists():
        print("No está %s" % f); return False
    ant = vid / "_anteriores"; ant.mkdir(exist_ok=True)
    orig = ant / ("%s_original.mp4" % f.stem)
    shutil.copy2(f, orig)
    tmp = f.with_suffix(".rev.mp4")
    r = subprocess.run([revisar_clips._ffmpeg(), "-v", "error", "-y", "-i", str(orig), "-vf", "reverse", "-an",
                        "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", str(tmp)], capture_output=True, text=True)
    if r.returncode != 0 or not tmp.exists():
        print("No pude invertir %s: %s" % (cid, r.stderr[-200:])); return False
    tmp.replace(f)
    print("INVERTIDO %s (mudo; el original quedó en %s)" % (cid, orig))
    return True


def descargas(a):
    if "--de" in a:
        return [Path(a[a.index("--de") + 1])]
    c = comun.config().get("descargas")
    return [Path(c)] if c else [Path.home() / "Downloads", Path.home() / "Descargas"]


def recoger(base, a, mover=True):
    datos = comun.leer_json(base / "_vids" / "vids.json", {})
    if not datos.get("clips"):
        print("Este trabajo no tiene tanda de Vids (falta `vids.py preparar`)."); return 5
    vid = base / "videos"; vid.mkdir(exist_ok=True)
    pref = "VIDS-%s-" % datos["clave"]
    nuevos = []
    if mover:
        for carpeta in descargas(a):
            if not carpeta.exists():
                continue
            hallados = sorted((f for f in carpeta.glob(pref + "*.mp4")), key=lambda f: f.stat().st_mtime)
            for f in hallados:   # del más viejo al más nuevo: la última toma de un clip es la que queda
                cid = re.sub(r"( \(\d+\))?$", "", f.stem[len(pref):])
                if cid not in datos["clips"] or f.stat().st_size < 100_000:
                    continue
                dst = vid / ("%s.mp4" % re.sub(r"[^\w.-]", "_", cid))
                if dst.exists():   # una toma anterior de ese clip: se guarda, no se pisa
                    ant = vid / "_anteriores"; ant.mkdir(exist_ok=True)
                    n = len(list(ant.glob(dst.stem + "_*.mp4"))) + 1
                    shutil.move(str(dst), str(ant / ("%s_%d.mp4" % (dst.stem, n))))
                shutil.move(str(f), str(dst)); nuevos.append(cid)
                if datos["clips"][cid].get("invertir"):
                    invertir(vid, cid)
    orden = datos.get("orden") or list(datos["clips"])
    estan = [c for c in orden if (vid / ("%s.mp4" % re.sub(r"[^\w.-]", "_", c))).exists()]
    faltan = [c for c in orden if c not in estan]
    if nuevos:
        print("Entraron ahora (%d): %s" % (len(nuevos), " ".join(dict.fromkeys(nuevos))))
    print("BAJADOS %d de %d · en %s" % (len(estan), len(orden), vid))
    if faltan:
        print("FALTAN (%d): %s" % (len(faltan), " ".join(faltan)))
        print("NO CERRAR la pestaña de Vids: lo que no se baja, se pierde. Bajar con VIDS.bajar() y repetir `recoger`.")
        return 1
    print("TODO BAJADO. Recién ahora se puede cerrar la pestaña de Vids. Sigue: revisar_clips.py \"%s\"" % base)
    return 0


def main(a):
    if len(a) < 2 or a[0] not in ("preparar", "recoger", "estado", "invertir"):
        print(__doc__); return 5
    base = Path(a[1]).resolve()
    if base.is_file():
        base = base.parent
    if a[0] == "preparar":
        return preparar(base, set(a[2:]))
    if a[0] == "invertir":
        return 0 if a[2:] and all([invertir(base / "videos", c) for c in a[2:]]) else 5
    return recoger(base, a[2:], mover=a[0] == "recoger")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
