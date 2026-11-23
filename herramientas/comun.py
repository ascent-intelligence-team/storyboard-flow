# -*- coding: utf-8 -*-
"""Piezas compartidas por las herramientas de storyboard-flow. Solo biblioteca estándar."""
import hashlib, json, os, sys, time, urllib.request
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
    try:
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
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


def config():
    """local/config.json con lo de esta máquina (perfil de Flow, puerto del tablero...)."""
    c = {"perfil": "trabajo", "puerto": PUERTO}
    c.update(leer_json(LOCAL / "config.json"))
    return c


def entorno():
    """Las variables que gflow necesita, para que nadie tenga que acordarse de ponerlas."""
    os.environ.setdefault("GFLOW_CLI_TELEMETRY", "0")
    os.environ.setdefault("GFLOW_CLI_UPDATE_CHECK", "0")
    casa = config().get("gflow_home")
    if casa and not os.environ.get("GFLOW_CLI_HOME"):
        os.environ["GFLOW_CLI_HOME"] = str(casa)


entorno()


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
    try:
        guardar_json(LOCAL / "ritmo.json", r)
    except OSError:
        pass


def clave(carpeta):
    """Identificador corto y estable de una carpeta de trabajo (para las direcciones del tablero)."""
    return hashlib.sha1(str(Path(carpeta).resolve()).lower().encode("utf-8")).hexdigest()[:10]


def registrar_trabajo(carpeta, titulo=""):
    """Anota la carpeta como el trabajo actual: el tablero la muestra primera."""
    carpeta = str(Path(carpeta).resolve())
    ruta = LOCAL / "trabajos.json"
    lista = [t for t in leer_json(ruta, []) if t.get("carpeta") != carpeta and os.path.isdir(t.get("carpeta", ""))]
    lista.insert(0, {"carpeta": carpeta, "titulo": titulo or Path(carpeta).name, "visto": time.time()})
    guardar_json(ruta, lista[:40])


def tablero_vivo(puerto=None):
    """La versión del tablero que ya está corriendo en ese puerto, o None."""
    try:
        with urllib.request.urlopen("http://127.0.0.1:%d/api/ping" % (puerto or config()["puerto"]), timeout=1.5) as r:
            return json.loads(r.read().decode("utf-8")).get("tablero")
    except Exception:  # noqa: BLE001
        return None


def asegurar_tablero(carpeta, titulo=""):
    """Registra el trabajo y, si el tablero no está abierto, lo lanza suelto. Devuelve su dirección."""
    import subprocess

    registrar_trabajo(carpeta, titulo)
    puerto = int(config()["puerto"])
    if not tablero_vivo(puerto):
        args = [sys.executable, str(Path(__file__).with_name("tablero.py")), "--servir", str(puerto)]
        nada = subprocess.DEVNULL
        if os.name == "nt":
            subprocess.Popen(args, stdin=nada, stdout=nada, stderr=nada, close_fds=True,
                             creationflags=0x00000008 | 0x00000200 | 0x08000000)  # suelto, sin ventana
        else:
            subprocess.Popen(args, stdin=nada, stdout=nada, stderr=nada, close_fds=True, start_new_session=True)
        for _ in range(40):
            if tablero_vivo(puerto):
                break
            time.sleep(0.15)
    return "http://localhost:%d/?t=%s" % (puerto, clave(carpeta))
