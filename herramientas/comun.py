# -*- coding: utf-8 -*-
"""Piezas compartidas por las herramientas de storyboard-flow. Solo biblioteca estándar."""
import hashlib, json, os, re, sys, time, urllib.request
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
LOCAL = SKILL / "local"  # lo de cada máquina: nunca se pisa al actualizar
PUERTO = 8794
IMAGEN = (".jpg", ".jpeg", ".png", ".webp")
VIDEO = (".mp4", ".mov", ".webm")

for _s in (sys.stdout, sys.stderr):  # la consola de Windows no siempre es UTF-8
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass


def version():
    try:
        return (SKILL / "VERSION").read_text(encoding="utf-8").strip()
    except OSError:
        return "?"


def leer_json(ruta, defecto=None):
    """El contenido del json, o «defecto» si no existe. Si existe pero justo otro proceso lo está
    reemplazando (pasa en Windows), se reintenta: nunca se confunde «ocupado» con «vacío»."""
    for intento in range(12):
        try:
            with open(ruta, encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError:
            break
        except (OSError, ValueError):
            time.sleep(0.02 * (intento + 1))
    return {} if defecto is None else defecto


def guardar_json(ruta, datos):
    """Escritura atómica: nadie lee nunca un archivo a medio escribir."""
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    tmp = ruta.with_name(ruta.name + ".%d.tmp" % os.getpid())
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
    for i in range(20):  # en Windows el reemplazo falla si otro proceso lo está leyendo justo ahora
        try:
            os.replace(tmp, ruta)
            return
        except PermissionError:
            time.sleep(0.05 * (i + 1))
    os.replace(tmp, ruta)


def variante():
    """«manual» en Director Ascent Manual (13-12 Jeis: sin gflow, para los que recién empiezan); «completa» si no."""
    try:
        return (SKILL / "VARIANTE").read_text(encoding="utf-8").strip() or "completa"
    except OSError:
        return "completa"


def config():
    """local/config.json con lo de esta máquina (perfil de Flow, puerto del tablero...)."""
    # "pausa": segundos al azar entre un prompt y el siguiente (ritmo de persona; ver SKILL.md §7). [0, 0] la apaga.
    c = {"perfil": "trabajo", "puerto": PUERTO, "pausa": [6, 12]}
    propio = leer_json(LOCAL / "config.json")
    c.update(propio)
    if "modo" not in propio:
        # 3.0: quien ya generaba en automático (tiene trabajos hechos) sigue en automático; una instalación nueva, manual.
        c["modo"] = "flow" if (LOCAL / "trabajos.json").exists() and variante() != "manual" else "manual"
        try:
            guardar_json(LOCAL / "config.json", dict(propio, modo=c["modo"]))
        except OSError:
            pass
    if variante() == "manual":
        # 14-12 Jeis: arranca en manual, pero puede pasar las IMÁGENES a automático con SU cuenta de Google
        # (Nano Banana es gratis). Los videos, siempre a mano.
        c["puerto"] = PUERTO + 1          # su propio centro de control: así conviven las dos en una máquina
    # Higgsfield: «conectado» = Claude genera la POLA MADRE con el MCP; «manual» = tarjeta para Soul en la web
    c.setdefault("higgsfield", "manual" if variante() == "manual" else "conectado")
    return c


def gflow_novedad(forzar=False):
    """(instalada, última publicada) de gflow. La última se pregunta a PyPI como mucho una vez cada 6 horas; si no hay
    internet devuelve la última que se supo. Sirve para avisar cuando Flow cambió y gflow quedó viejo (14-12 Jeis)."""
    import importlib.metadata
    try:
        tiene = importlib.metadata.version("gflow-cli")
    except Exception:  # noqa: BLE001
        tiene = None
    memo = leer_json(LOCAL / "gflow-ultima.json")
    if forzar or time.time() - memo.get("cuando", 0) > 6 * 3600:
        try:
            with urllib.request.urlopen("https://pypi.org/pypi/gflow-cli/json", timeout=6) as r:
                memo = {"cuando": time.time(), "ultima": json.loads(r.read().decode("utf-8"))["info"]["version"]}
            guardar_json(LOCAL / "gflow-ultima.json", memo)
        except Exception:  # noqa: BLE001
            pass
    return tiene, memo.get("ultima")


def gflow_pedido():
    """La versión de gflow que tiene que haber acá: la probada con la skill (requisitos.json), o una MÁS NUEVA que esta
    máquina instaló con gflow_actualizar.py porque Flow cambió. Cuando la skill alcanza esa versión, lo local se olvida."""
    probada = leer_json(SKILL / "herramientas" / "requisitos.json").get("gflow")
    propia = leer_json(LOCAL / "config.json").get("gflow")
    return propia if propia and version_tupla(propia) > version_tupla(probada) else probada


def version_tupla(v):
    return tuple(int(x) for x in re.findall(r"\d+", v or "")[:3])


def cambiar_modo(modo, clave="modo"):
    """«pasame a modo manual / automático»: lo deja anotado en local/config.json."""
    propio = leer_json(LOCAL / "config.json")
    propio[clave] = modo
    guardar_json(LOCAL / "config.json", propio)
    return modo


def entorno():
    """Las variables que gflow necesita, para que nadie tenga que acordarse de ponerlas."""
    os.environ.setdefault("GFLOW_CLI_TELEMETRY", "0")
    os.environ.setdefault("GFLOW_CLI_UPDATE_CHECK", "0")
    casa = config().get("gflow_home")
    if casa and not os.environ.get("GFLOW_CLI_HOME"):
        os.environ["GFLOW_CLI_HOME"] = str(casa)


entorno()


def cliente_kw():
    """Cómo abrir FlowApiClient sin ventana en cualquier versión de gflow.
    Hasta 0.10x recibía headless=...; desde 0.11x recibe visibility=... y por defecto la toma de la config (headless)."""
    import inspect
    from gflow_cli.api.client import FlowApiClient
    from gflow_cli.config import get_settings
    if "visibility" in inspect.signature(FlowApiClient.__init__).parameters:
        return {}
    return {"headless": get_settings().headless}


def ritmo():
    """Cuánto se le pidió a cada perfil en la última hora y cuándo lo marcó Flow."""
    return leer_json(LOCAL / "ritmo.json")


def ritmo_anotar(perfil, imagenes=0, marcada=False):
    r, ahora = ritmo(), time.time()
    p = r.setdefault(perfil, {})
    p["envios"] = [e for e in p.get("envios", []) if ahora - e[0] < 3600]
    if imagenes:
        p["envios"].append([ahora, imagenes])
    if marcada:
        p["marcada"] = ahora
        p["marcas"] = [t for t in p.get("marcas", []) if ahora - t < 6 * 3600] + [ahora]
    try:
        guardar_json(LOCAL / "ritmo.json", r)
    except OSError:
        pass


def perfiles():
    """Los perfiles de Flow de esta máquina, en el orden de local/config.json (el principal y los de repuesto)."""
    c, out = config(), []
    for p in list(c.get("perfiles") or []) + [c.get("perfil")]:
        if p and p not in out:
            out.append(p)
    return out


def descanso(lista=None):
    """Los perfiles que Flow marcó hace poco: [(perfil, hasta cuándo descansa)]."""
    r, ahora, out = ritmo(), time.time(), []
    base = float(config().get("enfriar_min", 20)) * 60
    for p in lista or perfiles():
        ultima = r.get(p, {}).get("marcada", 0)
        seguidas = max(1, len([t for t in r.get(p, {}).get("marcas", []) if ultima - t < 3 * 3600]))
        hasta = ultima + min(base * seguidas, 90 * 60)  # cada marca seguida alarga el descanso: insistir lo empeora
        if ahora < hasta:
            out.append((p, hasta))
    return out


def natural(s):
    """Clave para ordenar nombres como una persona: H2 antes que H10, 01b después de 01."""
    return [(0, int(x), "") if x.isdigit() else (1, 0, x.lower()) for x in re.findall(r"\d+|\D+", str(s))]


def orden_tanda(base):
    """id -> posición en el storyboard (21-12 Jeis: todo se muestra y se entrega EN ORDEN, nunca por hora de llegada).
    Manda el «plano» de cada prompt; a igual plano (o sin plano), el orden en que Claude lo escribió en la tanda."""
    filas = []
    try:
        archivos = sorted(Path(base).glob("*.json"), key=lambda p: p.stat().st_mtime)
    except OSError:
        return {}
    visto, primera = {}, None   # primera = la primera tanda que trae «plano» (lo anterior sin plano es la creadora: va antes)
    for nf, f in enumerate(archivos):
        try:
            if f.stat().st_size > 2_000_000:
                continue
            d = leer_json(f)
        except OSError:
            continue
        for pos, p in enumerate(d.get("prompts", []) if isinstance(d, dict) and isinstance(d.get("prompts"), list) else []):
            if not isinstance(p, dict) or p.get("id") is None:
                continue
            i, pl = str(p["id"]), p.get("plano")
            if i in visto and pl is None:
                continue           # una tanda de repetición sin «plano» no le cambia el lugar
            if pl is not None and primera is None:
                primera = nf
            visto[i] = (1 if pl is not None else (0 if primera is None else 2), natural(pl) if pl is not None else [],
                        nf if pl is None else 0, pos)
    for i, k in visto.items():
        filas.append((k, natural(i), i))
    return {i: n for n, (_, _, i) in enumerate(sorted(filas), 1)}


def en_orden(base, archivos, id_de=None):
    """Los archivos (rutas o nombres) en el orden del storyboard; lo que no es de ningún plano, al final por nombre."""
    orden = orden_tanda(base)
    id_de = id_de or (lambda n: re.sub(r"_\d+$", "", Path(n).stem))
    return sorted(archivos, key=lambda a: (orden.get(id_de(a), 10 ** 6), natural(Path(a).name)))


def correo(perfil):
    """El Gmail con el que esa cuenta inició sesión (lo guarda Chrome en su perfil), o «» si todavía no entró.
    21-12 Jeis: a la persona se le dice SIEMPRE el Gmail, nunca el nombre interno del perfil."""
    try:
        from gflow_cli import auth
        carpeta = Path(auth.profile_dir(perfil))
        try:   # gflow anota la cuenta con la que se entró; es lo más confiable
            t = (carpeta / ".gflow_account").read_text(encoding="utf-8", errors="replace").strip().split()
            if t and "@" in t[0]:
                return t[0]
        except OSError:
            pass
        d = leer_json(carpeta / "Default" / "Preferences")
        for a in d.get("account_info", []) if isinstance(d, dict) else []:
            if isinstance(a, dict) and "@" in str(a.get("email", "")):
                return a["email"]
    except Exception:  # noqa: BLE001
        pass
    return ""


def cuenta(perfil):
    """Cómo se le nombra una cuenta a la persona: su Gmail (o, si todavía no entró, «la cuenta sin iniciar sesión»)."""
    return correo(perfil) or "la cuenta «%s» (no pude leer su Gmail)" % perfil


def perfil_de(nombre):
    """El perfil interno a partir de lo que diga la persona: el Gmail (entero o lo de antes de la @) o el nombre."""
    n = str(nombre).strip().lower()
    lista = perfiles()
    if n in lista:
        return n
    for p in lista:
        c = correo(p).lower()
        if c and (c == n or c.split("@")[0] == n.split("@")[0]):
            return p
    return nombre


def cache_dir():
    """Dónde van las miniaturas del centro de control (se puede mudar con "cache" en local/config.json)."""
    return Path(config().get("cache") or LOCAL / "cache")


def limpiar_cache(dias=14):
    """Borra las miniaturas que nadie mira hace dos semanas: el caché no crece para siempre."""
    limite = time.time() - dias * 86400
    try:
        for f in cache_dir().rglob("*.jpg"):
            try:
                if f.stat().st_mtime < limite:
                    f.unlink()
            except OSError:
                pass
    except OSError:
        pass


def python_skill():
    """El python del entorno de la skill (el que tiene gflow), aunque esto corra con otro."""
    try:
        py = (LOCAL / "python.txt").read_text(encoding="utf-8").strip()
        if py and os.path.isfile(py):
            return py
    except OSError:
        pass
    return sys.executable


def suelto(args):
    """Lanza un proceso que sigue vivo aunque se cierre quien lo lanzó (sin ventana)."""
    import subprocess

    nada = subprocess.DEVNULL
    if os.name == "nt":
        return subprocess.Popen(args, stdin=nada, stdout=nada, stderr=nada, close_fds=True,
                                creationflags=0x00000008 | 0x00000200 | 0x08000000)
    return subprocess.Popen(args, stdin=nada, stdout=nada, stderr=nada, close_fds=True, start_new_session=True)


def clave(carpeta):
    """Identificador corto y estable de una carpeta de trabajo (para las direcciones del tablero)."""
    return hashlib.sha1(str(Path(carpeta).resolve()).lower().encode("utf-8")).hexdigest()[:10]


def registrar_trabajo(carpeta, titulo=""):
    """Anota la carpeta como el trabajo actual: el tablero la muestra primera."""
    carpeta = str(Path(carpeta).resolve())
    ruta = LOCAL / "trabajos.json"
    # Al guardar NO se filtra por «la carpeta existe»: si un disco o una carpeta no se ve justo en este momento,
    # el trabajo no se pierde de la lista (el centro de control simplemente no lo muestra hasta que vuelva).
    lista = [t for t in leer_json(ruta, []) if isinstance(t, dict) and t.get("carpeta")]
    viejo = next((t for t in lista if t.get("carpeta") == carpeta), {})
    nuevo = {"carpeta": carpeta, "titulo": titulo or viejo.get("titulo") or Path(carpeta).name, "visto": time.time()}
    if viejo.get("nombre"):  # el nombre que le puso la persona en el centro de control se conserva
        nuevo["nombre"] = viejo["nombre"]
    guardar_json(ruta, [nuevo] + [t for t in lista if t.get("carpeta") != carpeta][:59])
    acceso_directo(carpeta)


ACCESO = "ABRIR CENTRO DE CONTROL.html"


def acceso_directo(carpeta):
    """Un archivo en la carpeta del trabajo que, con doble clic, abre su centro de control (12-12 Jeis)."""
    try:
        url = "http://localhost:%d/?t=%s" % (int(config()["puerto"]), clave(carpeta))
        viejo = Path(carpeta) / "ABRIR PREVISUALIZACION.html"  # nombre hasta la 3.0.8
        if viejo.exists():
            viejo.unlink()
        f = Path(carpeta) / ACCESO
        html = ('<!doctype html><meta charset="utf-8"><title>Centro de control</title>'
                '<meta http-equiv="refresh" content="0;url=%s"><p style="font-family:sans-serif">Abriendo el centro de control… '
                'Si no abre: <a href="%s">%s</a> (Claude la levanta sola cuando trabaja en esta carpeta).</p>' % (url, url, url))
        if not f.exists() or f.read_text(encoding="utf-8", errors="replace") != html:
            f.write_text(html, encoding="utf-8")
    except OSError:
        pass


def tablero_vivo(puerto=None):
    """La versión del tablero que ya está corriendo en ese puerto, o None."""
    try:
        with urllib.request.urlopen("http://127.0.0.1:%d/api/ping" % (puerto or config()["puerto"]), timeout=1.5) as r:
            return json.loads(r.read().decode("utf-8")).get("tablero")
    except Exception:  # noqa: BLE001
        return None


def asegurar_tablero(carpeta, titulo=""):
    """Registra el trabajo y, si el tablero no está abierto, lo lanza suelto. Devuelve su dirección."""
    registrar_trabajo(carpeta, titulo)
    puerto = int(config()["puerto"])
    vivo = tablero_vivo(puerto)
    if vivo and vivo != version():  # quedó abierta una versión anterior: se cierra y se abre la nueva
        try:
            urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:%d/api/salir" % puerto, data=b"{}", method="POST"), timeout=2).read()
        except Exception:  # noqa: BLE001
            pass
        for _ in range(30):
            if not tablero_vivo(puerto):
                break
            time.sleep(0.1)
        vivo = tablero_vivo(puerto)
    if not vivo:
        suelto([python_skill(), str(Path(__file__).with_name("tablero.py")), "--servir", str(puerto)])
        for _ in range(40):
            if tablero_vivo(puerto):
                break
            time.sleep(0.15)
    return "http://localhost:%d/?t=%s" % (int(config()["puerto"]), clave(carpeta))
