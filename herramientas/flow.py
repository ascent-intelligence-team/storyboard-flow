# -*- coding: utf-8 -*-
"""Modo Flow (automático, para los editores con experiencia): genera TODA la tanda en Google Flow con una sola
apertura de Chrome, usando el modo tanda oficial de gflow («gflow run»), con la ventana VISIBLE (desde el 12-12 Flow
marca «actividad inusual» a los Chrome invisibles). Deja las imágenes en <out>/<ID>_<n>.jpg a medida que llegan y el
estado en vivo paral centro de control. Reemplaza al pegador, que dejó de andar con el editor nuevo de Flow.

«gflow run» acepta UNA referencia por imagen: cuando un prompt lleva varias (creadora + producto), se arma una sola
imagen con todas una al lado de la otra (_refs/) y el prompt lo aclara.

  <py> flow.py <tanda.json> [IDS...] [--perfil X]

Códigos: 0 listo · 1 faltan · 2 sin sesión · 3 cuenta marcada · 5 tanda mal escrita · 6 falta instalar · 7 no generó nada y gflow está viejo (actualizarlo) · 8 no generó nada (seguir a mano)
"""
import json, os, shutil, subprocess, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun  # noqa: E402

POSICION = {2: ["a la izquierda", "a la derecha"], 3: ["a la izquierda", "en el centro", "a la derecha"]}


def gflow_exe():
    d = Path(comun.python_skill()).parent
    for n in ("gflow.exe", "gflow"):
        if (d / n).exists():
            return str(d / n)
    return shutil.which("gflow")


def texto(p):
    if "text" in p:
        return p["text"]
    return json.dumps(p.get("json", {}), ensure_ascii=False)


def combinar(base, refs):
    """Una sola imagen con las referencias una al lado de la otra, misma altura, fondo blanco."""
    from PIL import Image
    d = base / "_refs"; d.mkdir(exist_ok=True)
    dst = d / ("%s.jpg" % "+".join(Path(r).stem for r in refs))
    if dst.exists():
        return dst
    h = 1200
    ims = []
    for r in refs:
        im = Image.open(base / r).convert("RGBA")
        fondo = Image.new("RGBA", im.size, "white"); fondo.alpha_composite(im); im = fondo.convert("RGB")
        ims.append(im.resize((int(im.width * h / im.height), h)))
    lienzo = Image.new("RGB", (sum(i.width for i in ims) + 40 * (len(ims) - 1), h), "white")
    x = 0
    for im in ims:
        lienzo.paste(im, (x, 0)); x += im.width + 40
    lienzo.save(dst, quality=92)
    return dst


def main(a):
    perfil = None
    if "--perfil" in a:
        i = a.index("--perfil"); perfil = a[i + 1]; a = a[:i] + a[i + 2:]
    if not a:
        print(__doc__); return 5
    tanda = Path(a[0]).resolve(); base = tanda.parent; solo = set(a[1:])
    cfg = json.loads(tanda.read_text(encoding="utf-8"))
    G = gflow_exe()
    if not G:
        print("FALTA INSTALAR: no encuentro gflow en el entorno de la skill (INSTALAR.md)"); return 6
    perfil = perfil or comun.config().get("perfil", "trabajo")
    prompts = [p for p in cfg["prompts"] if not solo or p["id"] in solo]
    count = int(cfg.get("count", 2)); out_rel = cfg.get("out", "sb"); out = base / out_rel; out.mkdir(exist_ok=True)
    filas = []
    for p in prompts:
        refs = list(p.get("refs", cfg.get("refs", [])))
        for r in refs:
            if not (base / r).is_file():
                print("TANDA MAL ESCRITA: %s pide %s y no existe" % (p["id"], r)); return 5
        t = texto(p)
        fila = {"text": "", "aspect_ratio": cfg.get("aspecto", "9:16"), "model": cfg.get("modelo_flow", "nano2"),
                "count": count, "output_filename": p["id"]}
        if len(refs) == 1:
            fila["ref"] = str((base / refs[0]).resolve())
        elif len(refs) > 1:
            pos = POSICION.get(len(refs), ["%dª" % (k + 1) for k in range(len(refs))])
            fila["ref"] = str(combinar(base, refs))
            t = ("La imagen adjunta junta %d referencias: %s. Donde el prompt dice «primera imagen» es la de %s, «segunda imagen» "
                 "la de %s. Usalas SOLO como referencia: la foto final es UNA escena nueva, no un collage.\n\n"
                 % (len(refs), ", ".join("%s: %s" % (pos[k], Path(r).stem) for k, r in enumerate(refs)), pos[0], pos[1])) + t
        fila["text"] = t[:2000]
        filas.append(fila)
    tmp = base / "_flow_tmp"; shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir()
    conf = {"profile": perfil, "output_dir": str(tmp), "prompts": filas}
    if cfg.get("project"):
        conf["project"] = cfg["project"]
    (tmp / "run.json").write_text(json.dumps(conf, ensure_ascii=False, indent=1), encoding="utf-8")

    est = {"tanda": tanda.name, "titulo": cfg.get("titulo", ""), "perfil": perfil, "carpeta": out_rel, "count": count,
           "inicio": time.time(), "fin": None, "fase": "pegando",
           "mensaje": "Generando en Flow (ventana visible, no la cierres)…", "version": comun.version(), "motor": "flow",
           "prompts": [{"id": p["id"], "plano": p.get("plano"), "estado": "pegado", "pedidas": count, "llegaron": 0,
                        "archivos": [], "motivo": ""} for p in prompts]}
    por_id = {x["id"]: x for x in est["prompts"]}
    comun.guardar_json(base / "estado.json", est)
    print("centro de control: %s" % comun.asegurar_tablero(base, cfg.get("titulo", "")), flush=True)

    env = dict(os.environ, GFLOW_CLI_TELEMETRY="0", GFLOW_CLI_UPDATE_CHECK="0")
    log = open(base / "log.txt", "a", encoding="utf-8")
    cmd = [G, "run", "--config", str(tmp / "run.json"), "--browser-visibility", "headed", "--profile", perfil]
    t0 = time.time()
    proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=env)
    vistos = set()

    def recoger():
        for f in sorted(list(tmp.glob("*.png")) + list(tmp.glob("*.jp*g"))):
            if f in vistos or f.name.startswith("run"):
                continue
            pid = f.stem.rsplit("_", 1)[0]
            x = por_id.get(pid)
            if not x:
                continue
            try:
                from PIL import Image
                im = Image.open(f); im.load()
            except Exception:  # noqa: BLE001 - todavía se está escribiendo
                continue
            vistos.add(f)
            n = 1
            while (out / ("%s_%d.jpg" % (pid, n))).exists():
                n += 1
            dst = out / ("%s_%d.jpg" % (pid, n))
            im.convert("RGB").save(dst, "JPEG", quality=92)
            x["llegaron"] += 1; x["archivos"].append("%s/%s" % (out_rel, dst.name))
            x["estado"] = "listo" if x["llegaron"] >= x["pedidas"] else "llegando"
            print("%s llegó %s (%.0fs)" % (time.strftime("%H:%M:%S"), dst.name, time.time() - t0), flush=True)
            comun.guardar_json(base / "estado.json", est)

    while proc.poll() is None:
        time.sleep(2); recoger()
    recoger(); log.close()
    salida = (base / "log.txt").read_text(encoding="utf-8", errors="replace")[-6000:]
    total = sum(x["llegaron"] for x in est["prompts"])
    comun.ritmo_anotar(perfil, imagenes=total)
    faltan = [x["id"] for x in est["prompts"] if not x["llegaron"]]
    for x in est["prompts"]:
        if not x["llegaron"]:
            x["estado"] = "falló"
    est.update(fin=time.time(), fase="listo" if not faltan else "faltan",
               mensaje="Listo" if not faltan else "Faltan: " + " ".join(faltan))
    comun.guardar_json(base / "estado.json", est)
    shutil.rmtree(tmp, ignore_errors=True)
    if "UNUSUAL_ACTIVITY" in salida and faltan:
        comun.ritmo_anotar(perfil, marcada=True)
        print("CUENTA MARCADA por Flow (perfil %s): esperar 30-60 min y repetir %s" % (perfil, " ".join(faltan))); return 3
    if faltan and ("not signed in" in salida.lower() or "auth login" in salida.lower()):
        print("SIN SESIÓN en «%s»: la persona corre  %s auth login --profile %s" % (perfil, G, perfil)); return 2
    if faltan and not total:
        tiene, ultima = comun.gflow_novedad(forzar=True)
        viejo = bool(tiene and ultima and comun.version_tupla(ultima) > comun.version_tupla(tiene))
        if viejo:
            print("FLOW NO GENERÓ NADA · gflow quedó viejo (está %s, salió %s): Flow cambió.\n"
                  "  1º ACTUALIZAR gflow:  gflow_actualizar.py   y repetir esta tanda.\n"
                  "  2º Solo si con la nueva tampoco genera:  gflow_actualizar.py --volver  y seguir A MANO →  manual.py prompts \"%s\"\n"
                  "  Avisar a Jeis cómo salió." % (tiene, ultima, tanda))
            return 7
        print("FLOW NO GENERÓ NADA y gflow %s es la última. No insistir: seguir A MANO →  manual.py prompts \"%s\"   y avisar a Jeis."
              % (tiene, tanda))
        return 8
    if faltan:
        print("FALTAN %s · llegaron %d imágenes en %.0fs. Repetir:  flow.py tanda.json %s" % (" ".join(faltan), total, time.time() - t0, " ".join(faltan))); return 1
    print("LISTO: %d imágenes de %d prompts en %.0fs" % (total, len(prompts), time.time() - t0)); return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
