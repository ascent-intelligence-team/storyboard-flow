# -*- coding: utf-8 -*-
"""Arma la carpeta «PARA EL EDITOR» de un trabajo, con los clips numerados en orden, ORDEN.txt y las notas (21-12).
La carpeta la arma Claude; el video lo edita el editor. Es la carpeta que lee el kit de edición de Ascent.

  <py> para_editor.py <trabajo> [--destino <carpeta>]

Lee <trabajo>/entrega.json (lo escribe Claude, ver recetas/entrega.md) y los clips de <trabajo>/videos/<ID>.mp4:

  {"nombre": "NYXELIA G1", "titulo": "NYXELIA · G1 «…» · ANIMADO 3D", "voz_en_off": true,
   "cabecera": ["3 videos: HOOK 1 + cuerpo · …", "RITMO: muy dinámico. …"],
   "partes": [{"nombre": "HOOK 1 (G1H1)", "clips": [
       {"id": "01-H1", "etq": "H1", "que": "se toca la cara preocupada", "frase": "Si se te están marcando las arrugas,",
        "tipo": "broll", "nota": "Usar solo los primeros 2 s"}]}],
   "notas": ["Cartel «…» en el segundo 3", "…"], "voz": ["voz/h1.mp3"], "guion": "guion.pdf", "referencia": "ref.mp4",
   "producto": ["producto.png"]}

tipo: "hablado" (va a 1 CLIPS HABLADOS, con su audio) · "broll" (2 B-ROLL; mudo si hay voz en off) · "popup" (3 POP-UP)
Un clip repetido en otra parte lleva "repite": true (no se copia de nuevo: en ORDEN.txt dice «volver a usar el NN»).
Si falta un clip, no arma nada y dice cuál. Destino por defecto: <carpeta de arriba>/PARA ENVIAR AL EDITOR/<nombre> · PARA EL EDITOR
"""
import json, re, shutil, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun  # noqa: E402

CARPETA = {"hablado": "1 CLIPS HABLADOS", "broll": "2 B-ROLL", "popup": "3 POP-UP"}
SIEMPRE = ["Sin animación en el segundo 0.", "Audio final a -14 LUFS.", "El archivo final se llama igual que el guion."]


def limpio(s, n=60):
    s = re.sub(r'[\\/:*?"<>|«»¿¡]', "", str(s)).strip().rstrip(".")
    return s[:n].strip()


def main(a):
    destino = None
    if "--destino" in a:
        i = a.index("--destino"); destino = Path(a[i + 1]); a = a[:i] + a[i + 2:]
    if not a:
        print(__doc__); return 5
    base = Path(a[0]).resolve()
    e = comun.leer_json(base / "entrega.json", None)
    if not e or not e.get("partes"):
        print("Falta %s (ver recetas/entrega.md)." % (base / "entrega.json")); return 5
    vid = base / "videos"
    archivo = lambda cid: vid / ("%s.mp4" % re.sub(r"[^\w.-]", "_", str(cid)))  # noqa: E731
    faltan = [c["id"] for p in e["partes"] for c in p["clips"] if not c.get("repite") and not archivo(c["id"]).exists()]
    faltan += [x for x in (e.get("voz") or []) + [e.get("guion"), e.get("referencia")] + (e.get("producto") or []) if x and not (base / x).exists()]
    if faltan:
        print("NO ARMÉ NADA. Falta: %s" % ", ".join(map(str, faltan))); return 1
    nombre = limpio(e.get("nombre") or base.name, 80)
    out = destino or (base.parent / "PARA ENVIAR AL EDITOR" / ("%s · PARA EL EDITOR" % nombre))
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    vo = bool(e.get("voz_en_off"))
    ff = None
    if vo:
        import revisar_clips
        ff = revisar_clips._ffmpeg()
    orden = [e.get("titulo") or nombre] + list(e.get("cabecera") or [])
    if vo and not any("MUDOS" in x.upper() for x in orden):
        orden.append("Nadie habla a cámara: los clips van MUDOS y la voz está en «1 VOZ EN OFF».")
    n, numero = 0, {}
    for parte in e["partes"]:
        orden += ["", parte["nombre"]]
        for c in parte["clips"]:
            cid = str(c["id"]); etq = c.get("etq") or re.sub(r"^\d+[a-z]?-", "", cid)
            frase = (" → «%s»" % c["frase"]) if c.get("frase") else ""
            nota = ("   " + c["nota"]) if c.get("nota") else ""
            if c.get("repite"):
                orden.append("   + volver a usar el %s (%s)%s%s" % (numero.get(cid, cid), c.get("que", ""), frase, nota)); continue
            n += 1; numero[cid] = "%02d" % n
            tipo = c.get("tipo") or ("broll" if vo else "hablado")
            d = out / CARPETA.get(tipo, CARPETA["broll"]); d.mkdir(exist_ok=True)
            dst = d / ("%02d %s %s.mp4" % (n, etq, limpio(c.get("que") or c.get("frase") or cid)))
            if vo and tipo != "hablado":   # con voz en off, el b-roll va mudo
                r = subprocess.run([ff, "-v", "error", "-y", "-i", str(archivo(cid)), "-an", "-c:v", "copy", str(dst)], capture_output=True)
                if r.returncode != 0 or not dst.exists():
                    shutil.copy2(archivo(cid), dst)
            else:
                shutil.copy2(archivo(cid), dst)
            orden.append("%02d %s%s%s" % (n, etq, frase or (" · " + c.get("que", "")), nota))
    if e.get("voz"):
        d = out / "1 VOZ EN OFF"; d.mkdir(exist_ok=True)
        for x in e["voz"]:
            shutil.copy2(base / x, d / Path(x).name)
    if e.get("referencia"):
        (out / "REFERENCIA").mkdir(exist_ok=True)
        shutil.copy2(base / e["referencia"], out / "REFERENCIA" / ("referencia" + Path(e["referencia"]).suffix))
    if e.get("guion"):
        shutil.copy2(base / e["guion"], out / ("GUION %s%s" % (nombre, Path(e["guion"]).suffix)))
    if e.get("producto"):
        (out / "PRODUCTO").mkdir(exist_ok=True)
        for x in e["producto"]:
            shutil.copy2(base / x, out / "PRODUCTO" / Path(x).name)
    if (base / "STORYBOARD.jpg").exists():
        shutil.copy2(base / "STORYBOARD.jpg", out / "STORYBOARD.jpg")
    (out / "ORDEN.txt").write_text("\n".join(orden) + "\n", encoding="utf-8")
    notas = [e.get("titulo") or nombre, ""] + ["- %s" % x for x in (e.get("notas") or [])] + ["", "ENTREGA (siempre):"] + ["- %s" % x for x in SIEMPRE]
    (out / "NOTAS PARA EL EDITOR.txt").write_text("\n".join(notas) + "\n", encoding="utf-8")
    print("CARPETA ARMADA: %s\n  %d clips numerados en orden%s · ORDEN.txt · NOTAS PARA EL EDITOR.txt"
          % (out, n, " (b-roll mudo)" if vo else ""))
    print("Leer ORDEN.txt y las notas antes de avisarle a la persona. Nada al cliente ni a Drive sin su ok.")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
