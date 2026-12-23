# -*- coding: utf-8 -*-
"""Modo Flow (automático, para los editores con experiencia): genera TODA la tanda en Google Flow con una sola
apertura de Chrome, usando el modo tanda oficial de gflow («gflow run»), con la ventana VISIBLE (desde el 12-12 Flow
marca «actividad inusual» a los Chrome invisibles). Deja las imágenes en <out>/<ID>_<n>.jpg a medida que llegan y el
estado en vivo paral centro de control. Reemplaza al pegador, que dejó de andar con el editor nuevo de Flow.

«gflow run» acepta UNA referencia por imagen: cuando un prompt lleva varias (creadora + producto), se arma una sola
imagen con todas una al lado de la otra (_refs/) y el prompt lo aclara.

  <py> flow.py <tanda.json> [IDS...] [--cuentas N] [--perfil X] [--madre-en-flow] [--no-esperar]

DOS TANDAS A LA VEZ: si al arrancar todas las cuentas están generando otra tanda, esta ESPERA (hasta 20 min) y arranca
sola apenas se libera una. --no-esperar: no espera, sale con código 9 y deja el link para seguir a mano.

--perfil X: SOLO si la persona pide una cuenta puntual. Sin eso, la tanda usa TODAS las cuentas libres (21-12 Jeis).
--madre-en-flow: solo con el ok explícito de la persona. La POLA MADRE va en Higgsfield, también al repetirla.

VARIAS CUENTAS (14-12 Jeis): si hay más de una cuenta de Flow conectada (cuentas.py), la tanda se reparte entre las
libres y se generan a la vez, una ventana de Chrome por cuenta. Dos tandas al mismo tiempo (dos storyboards) se
reparten las cuentas solas: una cuenta nunca genera dos tandas a la vez. --cuentas N limita cuántas usa esta tanda.

Códigos: 0 listo · 1 faltan · 2 sin sesión · 3 cuenta marcada · 5 tanda mal escrita · 6 falta instalar · 7 no generó nada y gflow está viejo (actualizarlo) · 8 no generó nada (seguir a mano)
· 9 ninguna cuenta libre (todas generando otra tanda o descansando)
· 10 Flow no abrió el inicio (la cuenta no tiene la sesión de Flow iniciada: cuentas.py entrar <cuenta>)
· 11 lo pedido es la POLA MADRE: va en Higgsfield, no en Flow

Cuando no pudo generar (3, 8, 9) o quedaron faltando, deja SOLO las tarjetas de lo que falta y el link «PARA SEGUIR A
MANO»: dárselo a la persona en ese mismo mensaje (21-12 Jeis: resolutivo, sin esperar a que lo pida).
A la persona, las cuentas se le nombran por su Gmail (comun.cuenta), nunca por el nombre interno del perfil.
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


def cuenta_lista(p):
    """¿Esta cuenta ya entró a Flow en el perfil de la skill?"""
    try:
        from gflow_cli import auth
        return auth.profile_dir(p).exists()
    except Exception:  # noqa: BLE001
        return True


RESERVAS = comun.LOCAL / "en-uso"


def reservar(p):
    """Marca la cuenta como «generando» (la renueva cada 2 s): otra tanda en paralelo no la usa."""
    RESERVAS.mkdir(parents=True, exist_ok=True)
    (RESERVAS / ("%s.txt" % p)).write_text(str(os.getpid()), encoding="utf-8")


def liberar(p):
    try:
        (RESERVAS / ("%s.txt" % p)).unlink()
    except OSError:
        pass


def ocupada(p):
    f = RESERVAS / ("%s.txt" % p)
    try:
        return time.time() - f.stat().st_mtime < 60   # si no se renovó en 1 min, esa tanda ya no está
    except OSError:
        return False


def es_madre(p):
    """La POLA MADRE (creadora nueva, sin referencia de cara) y lo marcado «donde: higgsfield» NO van en Flow."""
    if str(p.get("donde", "")).lower() == "higgsfield":
        return True
    t = texto(p).lstrip().upper()
    return t.startswith("POLA MADRE") and not p.get("refs")


def por_que_no(p):
    """Por qué una cuenta no entra en esta tanda (para decírselo a la persona), o «» si está libre."""
    if not cuenta_lista(p):
        return "no inició sesión"
    if ocupada(p):
        return "está generando otra tanda"
    d = dict(comun.descanso())
    if p in d:
        return "descansa hasta las %s (Flow la frenó)" % time.strftime("%H:%M", time.localtime(d[p]))
    return ""


def a_mano(tanda, ids):
    """Deja las tarjetas de lo que falta y devuelve el link directo, para seguir a mano sin esperar."""
    try:
        import contextlib, io, manual
        with contextlib.redirect_stdout(io.StringIO()):
            manual.cmd_prompts(str(tanda), set(ids))
        return "%s&vista=tarjetas" % comun.asegurar_tablero(Path(tanda).parent)
    except Exception as e:  # noqa: BLE001
        return "(no pude armar las tarjetas: %s → manual.py prompts \"%s\")" % (str(e)[:80], tanda)


def landing(log):
    """Flow mandó la cuenta a su página pública: la cuenta no está habilitada/estrenada en Flow (no lo arregla gflow)."""
    return "public landing page" in log or "flow.google.com/about" in log


def motivo_cuenta(log, p):
    """Qué le pasó a la cuenta y qué hay que hacer, en palabras para decirle a la persona."""
    if "UNUSUAL_ACTIVITY" in log:
        return "Flow la frenó por actividad inusual. No hay que hacer nada: descansa 30-60 min y vuelve sola"
    if "not signed in" in log.lower() or "auth login" in log.lower():
        return ("no tiene la sesión iniciada. Hay que iniciar sesión: Claude corre (en segundo plano)  cuentas.py entrar %s  "
                "y la persona entra con ese Gmail en la ventana que se abre" % p)
    if landing(log) or "new-project button" in log:
        return ("no tiene la sesión de Flow iniciada. Hay que iniciar sesión: Claude corre (en segundo plano)  cuentas.py "
                "entrar %s ; la persona entra con esa cuenta de Google y, si Flow muestra «Crear con Google Flow», lo toca "
                "y acepta" % p)
    return "falló por otra cosa (log-%s.txt). Claude corre  cuentas.py abrir %s  para ver qué muestra Flow con esa cuenta" % (p, p)


def elegir_perfiles(forzado, cuantas, filas):
    """Las cuentas para esta tanda: las que entraron a Flow, no descansan y no están generando otra tanda.
    --perfil X usa solo esa · --cuentas N usa como mucho N (por defecto: config «cuentas», o todas)."""
    if forzado:
        return [forzado] if not ocupada(forzado) else []
    descansan = {p for p, _ in comun.descanso()}
    libres = [p for p in comun.perfiles() if p not in descansan and not ocupada(p) and cuenta_lista(p)]
    tope = cuantas or int(comun.config().get("cuentas", 0) or 0) or len(libres)
    return libres[:max(1, min(tope, filas))] if libres else []


def main(a):
    perfil = None
    if "--perfil" in a:
        i = a.index("--perfil"); perfil = a[i + 1]; a = a[:i] + a[i + 2:]
    cuentas = 0
    if "--cuentas" in a:
        i = a.index("--cuentas"); cuentas = int(a[i + 1]); a = a[:i] + a[i + 2:]
    madre_ok = "--madre-en-flow" in a
    esperar = 0 if "--no-esperar" in a else 20
    a = [x for x in a if x not in ("--madre-en-flow", "--no-esperar")]
    if not a:
        print(__doc__); return 5
    if perfil:
        perfil = comun.perfil_de(perfil)
    tanda = Path(a[0]).resolve(); base = tanda.parent; solo = set(a[1:])
    cfg = json.loads(tanda.read_text(encoding="utf-8"))
    G = gflow_exe()
    if not G:
        print("FALTA INSTALAR: no encuentro gflow en el entorno de la skill (INSTALAR.md)"); return 6
    orden = comun.orden_tanda(base)
    prompts = [p for _, p in sorted(enumerate(p for p in cfg["prompts"] if not solo or p["id"] in solo),
                                    key=lambda x: (orden.get(str(x[1]["id"]), 10 ** 6), x[0]))]   # en el orden del storyboard
    madres = [p["id"] for p in prompts if es_madre(p)] if not madre_ok else []
    if madres:
        print("NO VA EN FLOW: %s es la POLA MADRE (o está marcada para Higgsfield). Va SIEMPRE en Higgsfield (Soul), también "
              "cuando se repite o se corrige: con el conector, o como tarjeta →  manual.py prompts \"%s\" %s\n"
              "  Pasarla a Flow solo si la persona lo pide con sus palabras (entonces: --madre-en-flow). Nunca por cuenta propia."
              % (" ".join(madres), tanda, " ".join(madres)), flush=True)
        prompts = [p for p in prompts if p["id"] not in madres]
        if not prompts:
            return 11
    count = int(cfg.get("count", 2)); out_rel = cfg.get("out", "sb"); out = base / out_rel; out.mkdir(exist_ok=True)
    filas = []
    vacios = [str(p.get("id")) for p in prompts if not (str(p.get("text") or "").strip() or p.get("json"))]
    if vacios:   # 22-12: con el texto en otro campo («prompt»), Flow recibía un prompt vacío y devolvía la referencia calcada
        print("TANDA MAL ESCRITA: sin texto %s. El prompt va en \"text\" o en \"json\"." % ", ".join(vacios)); return 5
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
    perfiles = elegir_perfiles(perfil, cuentas, len(filas))
    candidatas = [perfil] if perfil else comun.perfiles()
    if not perfiles and esperar and any(ocupada(p) for p in candidatas):
        print("ESPERANDO: todas las cuentas están generando otra tanda. Esta arranca sola apenas se libere una "
              "(hasta %d min; no hace falta hacer nada)." % esperar, flush=True)
        hasta = time.time() + esperar * 60
        while time.time() < hasta and any(ocupada(p) for p in candidatas):
            time.sleep(5)
            if elegir_perfiles(perfil, cuentas, len(filas)):
                time.sleep(4)   # la otra tanda suelta todas sus cuentas juntas: se les da un momento
                break
        perfiles = elegir_perfiles(perfil, cuentas, len(filas))
    if not perfiles and not perfil and not any(cuenta_lista(p) for p in comun.perfiles()):
        print("SIN SESIÓN: ninguna cuenta inició sesión en Flow todavía (%s). Claude corre en segundo plano  cuentas.py entrar %s"
              "  y la persona entra con su cuenta de Google" % (", ".join(comun.perfiles()), comun.perfiles()[0])); return 2
    if not perfiles:
        print("SIN CUENTA LIBRE: ninguna cuenta de Flow puede generar ahora.")
        for p in ([perfil] if perfil else comun.perfiles()):
            print("  · %s: %s" % (comun.cuenta(p), por_que_no(p) or "libre"))
        print("PARA SEGUIR A MANO YA (sin esperar): %s" % a_mano(tanda, [p["id"] for p in prompts]))
        return 9
    nombre = {p: comun.cuenta(p) for p in comun.perfiles() + perfiles}
    fuera = [(p, por_que_no(p)) for p in comun.perfiles() if p not in perfiles]
    print("CUENTAS de esta tanda (%d): %s" % (len(perfiles), ", ".join(nombre[p] for p in perfiles)), flush=True)
    for p, m in fuera:
        print("  no entra %s: %s" % (nombre[p], m or ("la tanda tiene %d imagen%s y no hace falta" % (len(filas), "" if len(filas) == 1 else "es")
                                                     if len(filas) <= len(perfiles) else "el tope es %d cuenta%s (cuentas.py usar 0 = todas)" % (len(perfiles), "" if len(perfiles) == 1 else "s"))), flush=True)
    est = {"tanda": tanda.name, "titulo": cfg.get("titulo", ""), "perfil": " + ".join(nombre[p] for p in perfiles), "carpeta": out_rel,
           "count": count, "inicio": time.time(), "fin": None, "fase": "pegando",
           "mensaje": "Generando en Flow con %d cuenta%s (%s ventana%s visible%s, no las cierres)…" % (
               len(perfiles), "s" if len(perfiles) > 1 else "", "una" if len(perfiles) == 1 else len(perfiles),
               "s" if len(perfiles) > 1 else "", "s" if len(perfiles) > 1 else ""),
           "version": comun.version(), "motor": "flow",
           "prompts": [{"id": p["id"], "plano": p.get("plano"), "estado": "pegado", "pedidas": count, "llegaron": 0,
                        "archivos": [], "motivo": "", "cuenta": None} for p in prompts]}
    por_id = {x["id"]: x for x in est["prompts"]}
    comun.guardar_json(base / "estado.json", est)
    print("centro de control: %s" % comun.asegurar_tablero(base, cfg.get("titulo", "")), flush=True)
    env = dict(os.environ, GFLOW_CLI_TELEMETRY="0", GFLOW_CLI_UPDATE_CHECK="0")
    t0 = time.time()
    vistos, tmps, logs = set(), {}, {}

    def recoger():
        for tmp in tmps.values():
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

    def ronda(cuentas_ronda, filas_ronda):
        """Reparte las filas entre las cuentas y las genera a la vez. Devuelve el final del log de cada cuenta."""
        grupos = {p: [] for p in cuentas_ronda}
        for k, f in enumerate(filas_ronda):
            grupos[cuentas_ronda[k % len(cuentas_ronda)]].append(f)
        grupos = {p: fs for p, fs in grupos.items() if fs}
        if len(grupos) > 1:
            print("Generando con %d cuentas a la vez: %s" % (len(grupos), ", ".join("%s (%d)" % (nombre.get(p, p), len(fs)) for p, fs in grupos.items())), flush=True)
        procs = {}
        for p, fs in grupos.items():
            for f in fs:
                por_id[f["output_filename"]]["cuenta"] = p
            tmp = base / ("_flow_tmp_%s" % p); shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir()
            conf = {"profile": p, "output_dir": str(tmp), "prompts": fs}
            if cfg.get("project") and len(perfiles) == 1:   # un proyecto de Flow es de UNA cuenta
                conf["project"] = cfg["project"]
            (tmp / "run.json").write_text(json.dumps(conf, ensure_ascii=False, indent=1), encoding="utf-8")
            tmps[p] = tmp
            reservar(p)
            logs[p] = base / ("log-%s.txt" % p) if len(perfiles) > 1 else base / "log.txt"
            inicio = logs[p].stat().st_size if logs[p].exists() else 0
            fh = open(logs[p], "a", encoding="utf-8")
            procs[p] = (subprocess.Popen([G, "run", "--config", str(tmp / "run.json"), "--browser-visibility", "headed",
                                          "--profile", p], stdout=fh, stderr=subprocess.STDOUT, env=env), fh, inicio)
        comun.guardar_json(base / "estado.json", est)
        try:
            while any(pr.poll() is None for pr, _, _ in procs.values()):
                time.sleep(2); recoger()
                for p, (pr, _, _) in procs.items():
                    if pr.poll() is None:
                        reservar(p)          # sigue viva: renueva la reserva
        finally:
            for p, (pr, fh, _) in procs.items():
                fh.close(); liberar(p)
        recoger()
        out_log = {}
        for p, (_, _, inicio) in procs.items():
            with open(logs[p], "rb") as fh:
                fh.seek(inicio); out_log[p] = fh.read().decode("utf-8", errors="replace")[-6000:]
        return out_log

    problemas = {}
    salidas = ronda(perfiles, filas)
    # una cuenta que no generó nada mientras otra sí: lo suyo pasa a las que andan (una vez)
    anduvieron = [p for p in salidas if any(x["cuenta"] == p and x["llegaron"] for x in est["prompts"])]
    caidas = [p for p in salidas if p not in anduvieron]
    faltan_filas = [f for f in filas if not por_id[f["output_filename"]]["llegaron"]]
    if anduvieron and caidas and faltan_filas:
        for p in caidas:
            problemas[p] = motivo_cuenta(salidas[p], p)
            print("La cuenta %s no generó: %s" % (nombre.get(p, p), problemas[p]), flush=True)
        print("Repito %s con %s…" % (" ".join(f["output_filename"] for f in faltan_filas), ", ".join(nombre.get(p, p) for p in anduvieron)), flush=True)
        salidas.update(ronda(anduvieron, faltan_filas))
    total = sum(x["llegaron"] for x in est["prompts"])
    def cerrar():
        for p in salidas:
            comun.ritmo_anotar(p, imagenes=sum(x["llegaron"] for x in est["prompts"] if x.get("cuenta") == p))
        faltan = [x["id"] for x in est["prompts"] if not x["llegaron"]]
        for x in est["prompts"]:
            if not x["llegaron"]:
                x["estado"] = "falló"
        est.update(fin=time.time(), fase="listo" if not faltan else "faltan",
                   mensaje="Listo" if not faltan else "Faltan: " + " ".join(faltan))
        comun.guardar_json(base / "estado.json", est)
        for tmp in tmps.values():
            shutil.rmtree(tmp, ignore_errors=True)
        # por cuenta: ¿la marcó Flow? ¿no tenía sesión?
        marcadas = [p for p in salidas if "UNUSUAL_ACTIVITY" in salidas[p]
                    and any(x["cuenta"] == p and not x["llegaron"] for x in est["prompts"])]
        sin_sesion = [p for p in salidas if ("not signed in" in salidas[p].lower() or "auth login" in salidas[p].lower())
                      and any(x["cuenta"] == p and not x["llegaron"] for x in est["prompts"])]
        for p in marcadas:
            comun.ritmo_anotar(p, marcada=True)
        if faltan and not total:
            if marcadas and len(marcadas) == len(perfiles):
                print("CUENTA MARCADA por Flow (%s): esperar 30-60 min y repetir %s" % (", ".join(nombre.get(p, p) for p in marcadas), " ".join(faltan)))
                print("PARA SEGUIR A MANO YA (sin esperar): %s" % a_mano(tanda, faltan)); return 3
            if sin_sesion and len(sin_sesion) == len(perfiles):
                print("SIN SESIÓN en %s: iniciar sesión → Claude corre en segundo plano  cuentas.py entrar <cuenta>  y la persona entra con esa cuenta" % ", ".join(sin_sesion)); return 2
            tiene, ultima = comun.gflow_novedad(forzar=True)
            viejo = bool(tiene and ultima and comun.version_tupla(ultima) > comun.version_tupla(tiene))
            sin_estrenar = [p for p in salidas if landing(salidas[p]) or "new-project button" in salidas[p]]
            seguro = all(landing(salidas[p]) for p in sin_estrenar)
            if sin_estrenar and len(sin_estrenar) == len(salidas) and (seguro or not viejo):
                # o la cuenta nunca entró a Flow (lo más común en una cuenta nueva) o Flow cambió su pantalla de inicio
                print("FLOW NO ABRIÓ EL INICIO en %s: la cuenta no tiene la sesión de Flow iniciada. Claude corre en segundo plano\n"
                      "  cuentas.py entrar <cuenta>   la persona entra con esa cuenta de Google (y toca «Crear con Google Flow» si sale) y se repite.\n"
                      "Si esa cuenta ya generaba antes: Flow cambió. Seguir A MANO →  manual.py prompts \"%s\"   y avisar a Jeis."
                      % (", ".join(sin_estrenar), tanda))
                return 10
            if viejo:
                print("FLOW NO GENERÓ NADA · gflow quedó viejo (está %s, salió %s): Flow cambió.\n"
                      "  1º ACTUALIZAR gflow:  gflow_actualizar.py   y repetir esta tanda.\n"
                      "  2º Solo si con la nueva tampoco genera:  gflow_actualizar.py --volver  y seguir A MANO →  manual.py prompts \"%s\"\n"
                      "  Avisar a Jeis cómo salió." % (tiene, ultima, tanda))
                return 7
            print("FLOW NO GENERÓ NADA y gflow %s es la última. No insistir: seguir A MANO y avisar a Jeis." % tiene)
            print("PARA SEGUIR A MANO YA: %s" % a_mano(tanda, faltan))
            return 8
        if marcadas:
            print("CUENTA MARCADA por Flow: %s (descansa 30-60 min; las otras siguen)." % ", ".join(nombre.get(p, p) for p in marcadas))
        if sin_sesion:
            print("SIN SESIÓN en %s: iniciar sesión → Claude corre en segundo plano  cuentas.py entrar <cuenta>  y la persona entra con esa cuenta" % ", ".join(sin_sesion))
        if faltan:
            print("FALTAN %s · llegaron %d imágenes en %.0fs. Repetir:  flow.py tanda.json %s" % (" ".join(faltan), total, time.time() - t0, " ".join(faltan)))
            if marcadas:
                print("PARA SEGUIR A MANO YA (si no quiere esperar el descanso): %s" % a_mano(tanda, faltan))
            return 1
        print("LISTO: %d imágenes de %d prompts en %.0fs con %s" % (total, len(prompts), time.time() - t0,
                                                                ", ".join(nombre[p] for p in perfiles))); return 0

    codigo = cerrar()
    for p, log in salidas.items():
        if not any(x["cuenta"] == p and x["llegaron"] for x in est["prompts"]) and p not in problemas:
            problemas[p] = motivo_cuenta(log, p)
    if problemas:
        print("\nAVISAR A LA PERSONA (cuentas con problemas; las demás siguen generando):")
        for p, m in problemas.items():
            print("  · la cuenta %s: %s." % (nombre.get(p, p), m))
    return codigo

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
