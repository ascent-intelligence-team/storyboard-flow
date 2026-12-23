# -*- coding: utf-8 -*-
"""Paso 1 · Analizar la referencia. Corta el video en planos (cambios de escena), saca un cuadro por plano,
transcribe la voz y asigna cada palabra a su plano. Deja todo en <carpeta>/:
  ref.json          planos [{n, desde, hasta, cuadro, voz}] + texto completo + «ritmo» (palabras por segundo al hablar)
  frames/planoN.jpg un cuadro del medio de cada plano (sirve de guía de encuadre para Flow)
  frames/planoN_mov.jpg  4 cuadros del plano de punta a punta: cómo se mueve (cámara, elementos, transición).
                    Es lo que se mira para la adaptación fiel (recetas/adaptacion-fiel.md) y para escribir el movimiento del clip
  _tira.jpg         la referencia a 2 fps, para mirarla entera de un vistazo
Uso: <python de la skill> analizar_ref.py <video_ref> <carpeta> [umbral=0.25]
La primera vez que transcribe baja el modelo de voz (~460 MB, un par de minutos)."""
import json, re, shutil, subprocess, sys
from pathlib import Path


def _ffmpeg():
    """El ffmpeg del sistema o, si no hay, el que trae el entorno de la skill."""
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:  # noqa: BLE001
        sys.exit("FALTA ffmpeg: correr el instalador de la skill")


FF = _ffmpeg()


def dur(v):
    p = subprocess.run([FF, "-hide_banner", "-i", str(v)], capture_output=True, text=True, errors="replace")
    m = re.search(r"Duration: (\d+):(\d+):([0-9.]+)", p.stderr)
    if not m:
        sys.exit("no pude leer la duración de %s" % v)
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))


def cortes(v, umbral):
    p = subprocess.run([FF, "-v", "info", "-i", str(v), "-vf", "select='gt(scene,%s)',showinfo" % umbral, "-f", "null", "-"],
                       capture_output=True, text=True, errors="replace")
    return [float(x) for x in re.findall(r"pts_time:([0-9.]+)", p.stderr)]


def transcribir(v):
    try:
        import truststore; truststore.inject_into_ssl()
    except Exception:  # noqa: BLE001
        pass
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("! falta faster-whisper (correr el instalador de la skill): sigo sin transcripción")
        return []
    m = WhisperModel("small", device="cpu", compute_type="int8")
    # 25-11: idioma automático. Casi todas las referencias son de marcas de afuera, en inglés; con language="es"
    # whisper «traducía» a cualquier cosa («soques de compresión», «reducir tu sueldo»).
    segs, info = m.transcribe(str(v), word_timestamps=True, vad_filter=True)
    print("idioma de la referencia: %s" % info.language, flush=True)
    return [{"t": w.word.strip(), "ini": round(w.start, 2), "fin": round(w.end, 2)} for s in segs for w in (s.words or [])]


def main(v, out, umbral=0.25):
    v, out = Path(v).resolve(), Path(out).resolve()
    (out / "frames").mkdir(parents=True, exist_ok=True)
    if v.parent != out:
        shutil.copy(v, out / "ref.mp4"); v = out / "ref.mp4"
    D = dur(v)
    cs = [c for c in cortes(v, umbral) if 0.4 < c < D - 0.4]
    bordes = [0.0] + cs + [D]
    palabras = transcribir(v)
    planos = []
    for i in range(len(bordes) - 1):
        a, b = bordes[i], bordes[i + 1]
        cuadro = "frames/plano%d.jpg" % (i + 1)
        subprocess.run([FF, "-v", "error", "-y", "-ss", "%.2f" % ((a + b) / 2), "-i", str(v), "-frames:v", "1",
                        "-vf", "scale=540:-2", "-q:v", "3", str(out / cuadro)], check=True)
        mov = "frames/plano%d_mov.jpg" % (i + 1)
        d = max(b - a, 0.2)
        subprocess.run([FF, "-v", "error", "-y", "-ss", "%.2f" % (a + 0.05), "-t", "%.2f" % max(d - 0.1, 0.1), "-i", str(v),
                        "-vf", "fps=%.4f,scale=270:-2,tile=4x1:padding=6:color=white" % (4.0 / max(d - 0.1, 0.1)),
                        "-frames:v", "1", "-q:v", "4", str(out / mov)], check=False)
        voz = " ".join(w["t"] for w in palabras if a <= (w["ini"] + w["fin"]) / 2 < b)
        planos.append({"n": i + 1, "desde": round(a, 2), "hasta": round(b, 2), "dura": round(b - a, 2), "cuadro": cuadro,
                       "movimiento": mov if (out / mov).exists() else None, "voz": voz})
    subprocess.run([FF, "-v", "error", "-y", "-i", str(v), "-vf", "fps=2,scale=180:-1,tile=8x12", "-frames:v", "1",
                    str(out / "_tira.jpg")], check=True)
    # ritmo al hablar: palabras por segundo, sin contar las pausas de más de 0,7 s (22-12: de acá salen los segundos de cada clip)
    habla = sum(w["fin"] - w["ini"] for w in palabras) + sum(
        g for g in (b["ini"] - a["fin"] for a, b in zip(palabras, palabras[1:])) if 0 < g < 0.7)
    ritmo = round(len(palabras) / habla, 1) if len(palabras) >= 8 and habla > 2 else None
    json.dump({"duracion": round(D, 2), "ritmo": ritmo, "planos": planos, "texto": " ".join(w["t"] for w in palabras), "palabras": palabras},
              open(out / "ref.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%.1f s · %d planos" % (D, len(planos)))
    if ritmo:
        print("Ritmo de la voz de la referencia: %.1f palabras por segundo. Los nuestros hablan fluido: ritmo.py dice los "
              "segundos de cada clip." % ritmo)
    for p in planos:
        print("  %d  %5.2f-%5.2f  %s" % (p["n"], p["desde"], p["hasta"], p["voz"]))
    print("mirar: %s y los cuadros de frames/" % (out / "_tira.jpg"))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 0.25)
