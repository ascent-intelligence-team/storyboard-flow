# -*- coding: utf-8 -*-
"""Doctor de storyboard-flow: dice qué anda y qué falta, con el paso exacto para arreglarlo.

  <python de la skill> doctor.py            chequeo rápido, sin abrir Flow (2 s)
  <python de la skill> doctor.py --sesion   además abre Flow fuera de pantalla y confirma la sesión (gratis, ~15 s)
  <python de la skill> doctor.py --prueba   además genera 2 imágenes de prueba en Flow (modo flow, ventana visible) y las deja en el centro de control
      --perfil X  para probar otro perfil que el de local/config.json

Sale con 0 si todo está listo y con 1 si falta algo (lo lista al final)."""
import asyncio, importlib.metadata, json, os, shutil, subprocess, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun  # noqa: E402

H = Path(__file__).resolve().parent
faltan, avisos = [], []


def ok(t):
    print("  OK     " + t, flush=True)


def falta(t, arreglo):
    print("  FALTA  " + t, flush=True)
    faltan.append("%s → %s" % (t, arreglo))


def aviso(t):
    print("  OJO    " + t, flush=True)
    avisos.append(t)


def chrome():
    if os.name == "nt":
        cand = [os.path.join(os.environ.get(v, ""), r"Google\Chrome\Application\chrome.exe")
                for v in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA")]
    elif sys.platform == "darwin":
        cand = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                os.path.expanduser("~/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")]
    else:
        cand = [shutil.which("google-chrome") or "", shutil.which("google-chrome-stable") or ""]
    return next((c for c in cand if c and os.path.isfile(c)), None)


def git(*a, t=20):
    return subprocess.run(["git", "-C", str(comun.SKILL)] + list(a), capture_output=True, text=True, timeout=t,
                          encoding="utf-8", errors="replace")


def cuidar_git():
    """En las máquinas del equipo la skill solo BAJA versiones: publicar queda trabado a propósito."""
    if not (comun.SKILL / ".git").exists() or not shutil.which("git"):
        return aviso("la skill no vino de GitHub (sin .git): no se va a poder actualizar sola")
    try:
        if comun.config().get("mantenedor"):
            if "no-se-publica" in git("remote", "get-url", "--push", "origin").stdout:
                git("remote", "set-url", "--push", "origin", git("remote", "get-url", "origin").stdout.strip())
            return ok("skill en modo mantenedor (esta máquina publica las versiones)")
        if "no-se-publica" not in git("remote", "get-url", "--push", "origin").stdout:
            git("remote", "set-url", "--push", "origin", "no-se-publica-desde-esta-maquina")
        ok("skill conectada a GitHub (recibe versiones nuevas; no publica)")
    except Exception as e:  # noqa: BLE001
        aviso("git no respondió (%s)" % str(e)[:60])


def basico(perfil):
    req = comun.leer_json(H / "requisitos.json")
    print("storyboard-flow %s · Python %s" % (comun.version(), sys.version.split()[0]))
    cuidar_git()
    try:
        v = importlib.metadata.version("gflow-cli")
        pide = comun.gflow_pedido()
        if pide and v != pide:
            falta("gflow-cli %s (la skill está probada con %s)" % (v, pide), "correr el instalador de la skill")
        elif pide != req.get("gflow"):
            ok("gflow-cli %s (actualizado en esta máquina; la skill está probada con %s)" % (v, req.get("gflow")))
        else:
            ok("gflow-cli %s" % v)
    except importlib.metadata.PackageNotFoundError:
        falta("gflow-cli", "correr el instalador de la skill")
    c = chrome()
    ok("Google Chrome") if c else falta("Google Chrome (Flow se maneja con él)", "instalar Chrome desde google.com/chrome")
    try:
        import PIL
        ok("Pillow %s (hojas, pares y miniaturas)" % PIL.__version__)
    except ImportError:
        falta("Pillow", "correr el instalador de la skill")
    try:
        import imageio_ffmpeg
        imageio_ffmpeg.get_ffmpeg_exe()
        ok("ffmpeg (analizar videos de referencia)")
    except Exception:  # noqa: BLE001
        ok("ffmpeg del sistema") if shutil.which("ffmpeg") else aviso("sin ffmpeg: no se van a poder analizar videos de referencia (el resto anda)")
    try:
        import faster_whisper  # noqa: F401
        ok("faster-whisper (transcribir la referencia)")
    except ImportError:
        aviso("sin faster-whisper: la referencia se analiza sin transcripción (el resto anda)")
    if comun.config().get("modo") == "manual":
        ok("modo manual: las imágenes y los videos se generan en Flow, en el navegador")
    else:
        try:
            from gflow_cli import auth
            pdir = auth.profile_dir(perfil)
            if pdir.exists():
                ok("perfil de Flow «%s»" % perfil)
                for otro in comun.config().get("perfiles") or []:
                    if otro != perfil:
                        ok("perfil de repuesto «%s»" % otro) if auth.profile_dir(otro).exists() else aviso(
                            "el perfil de repuesto «%s» todavía no entró a Flow (auth login --profile %s)" % (otro, otro))
            else:
                falta("el perfil «%s» todavía no entró a Flow" % perfil, "la persona corre:  %s auth login --profile %s   (ver INSTALAR.md, paso 3)" % (gflow_exe(), perfil))
        except Exception as e:  # noqa: BLE001
            aviso("no pude mirar el perfil (%s)" % str(e)[:80])
    vivo = comun.tablero_vivo()
    ok("centro de control abierto en http://localhost:%d" % comun.config()["puerto"]) if vivo else ok("centro de control: se abre solo con la primera tanda")
    anotar_entorno()


def gflow_exe():
    exe = Path(sys.executable).with_name("gflow.exe" if os.name == "nt" else "gflow")
    return '"%s"' % exe if exe.exists() else "gflow"


def anotar_entorno():
    """local/python.txt y local/entorno.json: para que los comandos de SKILL.md no dependan del PATH."""
    comun.LOCAL.mkdir(parents=True, exist_ok=True)
    (comun.LOCAL / "python.txt").write_text(sys.executable.replace("\\", "/"), encoding="utf-8")
    comun.guardar_json(comun.LOCAL / "entorno.json", {"python": sys.executable, "gflow": gflow_exe().strip('"'),
                                                      "so": sys.platform, "version": comun.version(), "visto": time.strftime("%Y-%m-%d %H:%M")})
    if not (comun.LOCAL / "config.json").exists():
        comun.guardar_json(comun.LOCAL / "config.json", {"perfil": "trabajo", "puerto": comun.PUERTO})
    reglas = comun.LOCAL / "REGLAS.md"
    if not reglas.exists():
        reglas.write_text("# Mis reglas (solo en esta máquina)\n\nAcá van las reglas y gustos tuyos. Una actualización nunca toca este archivo.\n"
                          "Si una regla le sirve a todo el equipo, pasásela a Jeis para que la sume a las de la casa.\n\n"
                          "| Qué pasó | Cómo se evita |\n|---|---|\n", encoding="utf-8")


async def sesion(perfil):
    from gflow_cli._cli_helpers import _make_provider_dir, _resolve_profile
    from gflow_cli.api.client import FlowApiClient
    from gflow_cli.api.transports.migrated_composer import read_credits
    from gflow_cli.config import get_settings
    t = time.time()
    try:
        async with FlowApiClient(profile_dir=_make_provider_dir(_resolve_profile(perfil)), **comun.cliente_kw(),
                                 transport=None) as client:
            c = await read_credits(client.transport._page)
            ok("sesión de Flow abierta en «%s» · %s créditos para video (las imágenes no gastan) · %.0f s" % (perfil, c.credits, time.time() - t))
    except SystemExit:
        falta("el perfil «%s» no existe" % perfil, "la persona corre:  %s auth login --profile %s" % (gflow_exe(), perfil))
    except Exception as e:  # noqa: BLE001
        falta("no hay sesión de Flow en «%s» (%s)" % (perfil, type(e).__name__),
              "la persona corre:  %s auth login --profile %s  y entra con su cuenta de Google hasta ver sus proyectos de Flow" % (gflow_exe(), perfil))


def prueba(perfil):
    carpeta = comun.LOCAL / "prueba"
    (carpeta / "sb").mkdir(parents=True, exist_ok=True)
    try:
        from PIL import Image
        logo = Image.open(H / "tablero" / "logo.png").convert("RGBA")
        lienzo = Image.new("RGB", (720, 720), "white")
        logo = logo.resize((480, round(480 * logo.height / logo.width)))
        negro = Image.new("RGBA", logo.size, (0, 0, 0, 255))
        lienzo.paste(negro, ((720 - logo.width) // 2, (720 - logo.height) // 2), logo.split()[3])
        lienzo.save(carpeta / "logo.jpg", quality=92)
        refs = ["logo.jpg"]
    except Exception:  # noqa: BLE001
        refs = []
    foto = "Foto real de iPhone, vertical 9:16, luz natural de ventana, leve grano. Sin texto agregado."
    tanda = {"titulo": "Prueba de instalación", "out": "sb", "count": 1, "refs": [], "prompts": [
        {"id": "A", "json": {"escena": "Escritorio de madera clara con una notebook cerrada, una planta y una taza de café. Nadie en cuadro.", "foto": foto}},
        {"id": "B", "refs": refs, "json": {"escena": "Una taza de cerámica blanca sobre una mesa de madera clara" +
                                           (", con EXACTAMENTE el logo de la imagen impreso en negro en el frente." if refs else "."), "foto": foto}}]}
    comun.guardar_json(carpeta / "tanda.json", tanda)
    print("\nPrueba: 2 imágenes (una con referencia). Tarda alrededor de un minuto…", flush=True)
    r = subprocess.run([sys.executable, str(H / "flow.py"), str(carpeta / "tanda.json")] + (["--perfil", perfil] if perfil else []))
    if r.returncode == 0:
        ok("la prueba generó las 2 imágenes: mirarlas en http://localhost:%d/?t=%s" % (comun.config()["puerto"], comun.clave(carpeta)))
    else:
        arreglo = {2: "entrar a Flow (auth login) y repetir", 3: "esperar 30-60 min o usar otro perfil: Flow marcó esta cuenta por actividad inusual",
                   4: "cerrar la otra generación y repetir"}.get(r.returncode, "leer el mensaje de arriba y local/prueba/log.txt")
        falta("la prueba de imágenes no terminó (código %d)" % r.returncode, arreglo)


if __name__ == "__main__":
    args = sys.argv[1:]
    forzado = args[args.index("--perfil") + 1] if "--perfil" in args else None
    perfil = forzado or comun.config()["perfil"]
    basico(perfil)
    if comun.config().get("modo") != "manual":
        tiene, ultima = comun.gflow_novedad()
        if tiene and ultima and comun.version_tupla(ultima) > comun.version_tupla(tiene):
            aviso("salió gflow %s y acá está %s. Si las imágenes automáticas fallan: 1º gflow_actualizar.py y repetir; "
                  "2º si tampoco, seguir a mano (manual.py). Avisar a Jeis." % (ultima, tiene))
    if ("--sesion" in args or "--prueba" in args) and not faltan:
        asyncio.run(sesion(perfil))
    if "--prueba" in args and not faltan:
        prueba(forzado)
    print()
    if faltan:
        print("FALTA:\n  - " + "\n  - ".join(faltan))
    else:
        print("TODO LISTO." + ("" if "--sesion" in args or "--prueba" in args or comun.config().get("modo") == "manual"
                               else "  (para confirmar la sesión de Flow: doctor.py --sesion)"))
    sys.exit(1 if faltan else 0)
