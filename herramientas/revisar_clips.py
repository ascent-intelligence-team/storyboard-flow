# -*- coding: utf-8 -*-
"""Revisa los clips de un trabajo ANTES de decir que están listos (21-12, reporte de diciembre).

  <py> revisar_clips.py <trabajo> [IDS...] [--sin-voz]

Mira <trabajo>/videos/<ID>.mp4 contra prompts.json y deja en <trabajo>/videos/_revision/:
  · revision.md      por clip: medidas, segundos (pedidos y reales), si trae audio, lo que dice y qué palabras faltan
  · cuadros_NN.jpg   una fila por clip: la imagen aprobada + 5 cuadros del clip. HAY QUE MIRARLAS TODAS.
Lo que dice se compara con el guion usando whisper (si está instalado: faster-whisper). Los clips mudos no se escuchan.
Códigos: 0 revisado (leer revision.md) · 1 hay clips con algo para mirar · 5 mal pedido
"""
import difflib, json, re, shutil, subprocess, sys, tempfile, unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun  # noqa: E402


def _ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:  # noqa: BLE001
        sys.exit("FALTA ffmpeg: correr el instalador de la skill")


def medir(ff, v):
    p = subprocess.run([ff, "-hide_banner", "-i", str(v)], capture_output=True, text=True, errors="replace")
    t = p.stderr
    d = re.search(r"Duration: (\d+):(\d+):([\d.]+)", t)
    s = re.search(r"Video:.*?(\d{3,4})x(\d{3,4})", t)
    return {"seg": (int(d.group(1)) * 3600 + int(d.group(2)) * 60 + float(d.group(3))) if d else 0.0,
            "ancho": int(s.group(1)) if s else 0, "alto": int(s.group(2)) if s else 0, "audio": "Audio:" in t}


def palabras(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return [w for w in re.findall(r"[a-zñ]+", s)]


def dialogo(texto):
    m = re.search(r"Dice SOLO este texto[^:]*:\s*[\"“«](.+?)[\"”»]\s*(?:\n|$)", texto, re.S)
    return m.group(1).strip() if m else ""


def main(a):
    sin_voz = "--sin-voz" in a
    a = [x for x in a if x != "--sin-voz"]
    if not a:
        print(__doc__); return 5
    base = Path(a[0]).resolve(); solo = set(a[1:])
    try:
        ref = float(json.loads((base / "ref.json").read_text(encoding="utf-8")).get("ritmo") or 0)
    except (OSError, ValueError, TypeError):
        ref = 0
    lento = 2.8   # 22-12 Jeis: son videos que venden, hablan fluido (ritmo de TikTok). Menos de 2,8 palabras por segundo es lento
    de_ref = " (la referencia habla a %.1f)" % ref if ref else ""
    vid = base / "videos"
    prompts = {}
    for g in comun.leer_json(base / "prompts.json", {}).get("grupos", []):
        for p in g.get("prompts", []):
            prompts[str(p.get("id"))] = p
    pedidos = comun.leer_json(base / "_vids" / "vids.json", {}).get("clips", {})
    orden = [i for i in prompts if (vid / ("%s.mp4" % re.sub(r"[^\w.-]", "_", i))).exists()]
    orden += sorted(f.stem for f in vid.glob("*.mp4") if f.stem not in {re.sub(r"[^\w.-]", "_", i) for i in prompts})
    if solo:
        orden = [i for i in orden if i in solo]
    if not orden:
        print("No hay clips en %s" % vid); return 5
    from PIL import Image, ImageDraw
    ff = _ffmpeg()
    rev = vid / "_revision"; rev.mkdir(exist_ok=True)
    for f in rev.glob("cuadros_*.jpg"):
        f.unlink()
    modelo = None
    if not sin_voz and any(dialogo(prompts.get(i, {}).get("text", "")) for i in orden):
        try:
            from faster_whisper import WhisperModel
            modelo = WhisperModel("small", device="cpu", compute_type="int8")
        except Exception as e:  # noqa: BLE001
            print("Sin whisper (%s): los clips hablados hay que ESCUCHARLOS uno por uno contra el guion." % str(e)[:60])
    AN, AL, N = 144, 256, 5
    filas, lineas, mirar = [], ["# Revisión de clips · %s" % base.name, ""], []
    tmp = Path(tempfile.mkdtemp(prefix="revclips_"))
    for cid in orden:
        v = vid / ("%s.mp4" % re.sub(r"[^\w.-]", "_", cid))
        m = medir(ff, v); p = prompts.get(cid, {})
        pedido = (pedidos.get(cid) or {}).get("seg") or p.get("duracion")
        notas = []
        if m["ancho"] and (m["ancho"], m["alto"]) != (720, 1280):
            notas.append("mide %dx%d (se pidió 720x1280)" % (m["ancho"], m["alto"]))
        if pedido and abs(m["seg"] - float(pedido)) > 1.2:
            notas.append("dura %.1f s y se pidieron %s" % (m["seg"], pedido))
        dice = ""; ritmo = 0
        guion = dialogo(p.get("text", ""))
        if guion and not m["audio"]:
            notas.append("es hablado y NO trae audio")
        if guion and modelo and m["audio"]:
            segs, _ = modelo.transcribe(str(v), language="es", beam_size=5)
            segs = list(segs)
            dice = " ".join(s.text.strip() for s in segs).strip()
            g, d = palabras(guion), palabras(dice)
            habla = (segs[-1].end - segs[0].start) if segs else 0
            ritmo = len(d) / habla if habla > 0.5 else 0
            if ritmo and len(g) >= 6 and ritmo < lento and str(p.get("ritmo", "")).lower() != "lento":
                notas.append("habla LENTO: %.1f palabras por segundo%s. Tiene que ir fluido: repetirlo con menos segundos" % (ritmo, de_ref))
            faltan = [g[i] for op, i1, i2, _, _ in difflib.SequenceMatcher(None, g, d, autojunk=False).get_opcodes()
                      if op in ("delete", "replace") for i in range(i1, i2)]
            if len(faltan) > 0:
                notas.append("no se escucha: «%s» (puede ser whisper: escucharlo)" % " ".join(faltan[:12]))
        fila = Image.new("RGB", (AN * (N + 1) + 8, AL + 18), "white")
        dr = ImageDraw.Draw(fila)
        dr.text((3, 2), "%s · %.1f s · %dx%d%s" % (cid, m["seg"], m["ancho"], m["alto"], "" if not notas else "  ⚠ " + notas[0][:70]),
                fill="black" if not notas else (180, 0, 0))
        img = base / p["imagen"] if p.get("imagen") else None
        if img and img.exists():
            fila.paste(Image.open(img).convert("RGB").resize((AN, AL)), (0, 18))
        for k in range(N):
            t = max(0.0, min(m["seg"] - 0.08, m["seg"] * k / (N - 1))) if m["seg"] else 0
            out = tmp / ("%d.jpg" % k)
            subprocess.run([ff, "-v", "error", "-y", "-ss", "%.2f" % t, "-i", str(v), "-frames:v", "1", "-vf",
                            "scale=%d:%d" % (AN, AL), str(out)], capture_output=True)
            if out.exists():
                fila.paste(Image.open(out).convert("RGB"), (AN * (k + 1) + 8, 18)); out.unlink()
        filas.append(fila)
        lineas.append("## %s%s" % (cid, "  ⚠" if notas else ""))
        lineas.append("- %dx%d · %.1f s (pedidos: %s) · %s" % (m["ancho"], m["alto"], m["seg"], pedido or "—", "con audio" if m["audio"] else "mudo"))
        if guion:
            lineas.append("- Guion: «%s»" % guion)
            lineas.append("- Dice:  «%s»" % (dice or "(sin whisper: escucharlo)"))
            if ritmo:
                lineas.append("- Ritmo: %.1f palabras por segundo" % ritmo)
        for n in notas:
            lineas.append("- ⚠ %s" % n)
        lineas.append("")
        if notas:
            mirar.append("%s: %s" % (cid, "; ".join(notas)))
    shutil.rmtree(tmp, ignore_errors=True)
    hojas = []
    for k in range(0, len(filas), 6):
        grupo = filas[k:k + 6]
        hoja = Image.new("RGB", (grupo[0].width, sum(f.height for f in grupo)), "white")
        y = 0
        for f in grupo:
            hoja.paste(f, (0, y)); y += f.height
        ruta = rev / ("cuadros_%02d.jpg" % (k // 6 + 1)); hoja.save(ruta, quality=88); hojas.append(ruta)
    (rev / "revision.md").write_text("\n".join(lineas), encoding="utf-8")
    print("REVISADOS %d clips → %s" % (len(orden), rev / "revision.md"))
    print("MIRAR TODAS las hojas de cuadros (primera columna = la imagen aprobada):")
    for h in hojas:
        print("  %s" % h)
    print("Buscar: cara o ropa que cambia, manos raras, objetos que cambian de mano, bocas hablando en los mudos, "
          "producto o etiqueta deformados, texto. Lo que se salva cortando se anota («usar solo 0-2 s»); lo demás se rehace.")
    if mirar:
        print("PARA MIRAR (%d):\n  %s" % (len(mirar), "\n  ".join(mirar)))
        return 1
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
