# -*- coding: utf-8 -*-
"""Cuando Flow cambia y gflow queda viejo (flow.py sale con 7): poner el gflow más nuevo en el entorno de la skill.

  <py> gflow_actualizar.py            instala la última versión publicada de gflow y lo deja anotado en esta máquina
  <py> gflow_actualizar.py --volver   vuelve a la versión con la que está probada la skill

Después de actualizar: repetir la tanda (flow.py). Si con la nueva tampoco genera:  --volver  y seguir a mano.
Códigos: 0 quedó instalada · 1 no se pudo (queda como estaba) · 2 ya estaba al día
"""
import os, shutil, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun  # noqa: E402

H = Path(__file__).resolve().parent


def uv_exe():
    u = shutil.which("uv")
    if u:
        return u
    for d in (Path.home() / ".local" / "bin", Path.home() / ".cargo" / "bin"):
        for n in ("uv.exe", "uv"):
            if (d / n).exists():
                return str(d / n)
    return None


def instalada(py):
    r = subprocess.run([py, "-c", "import importlib.metadata as m; print(m.version('gflow-cli'))"],
                       capture_output=True, text=True)
    return r.stdout.strip() or None


def poner(py, v):
    uv = uv_exe()
    cmd = [uv, "pip", "install", "--python", py, "gflow-cli==%s" % v] if uv else [py, "-m", "pip", "install", "gflow-cli==%s" % v]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", env=dict(os.environ, GFLOW_CLI_TELEMETRY="0"))
    if r.returncode != 0:
        print((r.stderr or r.stdout).strip()[-600:])
    return instalada(py) == v


def main(a):
    py = comun.python_skill()
    probada = comun.leer_json(H / "requisitos.json").get("gflow")
    tiene = instalada(py)
    if "--volver" in a:
        if tiene != probada and not poner(py, probada):
            print("NO SE PUDO volver a gflow %s. Correr el instalador de la skill." % probada); return 1
        comun.cambiar_modo("", "gflow")
        print("gflow %s (la versión probada con la skill). Seguir a mano:  manual.py prompts <tanda>" % probada); return 0
    _, ultima = comun.gflow_novedad(forzar=True)
    if not ultima:
        print("NO SE PUDO: no hay conexión para buscar la última versión de gflow. Seguir a mano."); return 1
    if comun.version_tupla(ultima) <= comun.version_tupla(tiene):
        print("gflow %s ya es la última: el problema no es la versión. Seguir a mano y avisar a Jeis." % tiene); return 2
    print("Actualizando gflow %s → %s (un minuto)…" % (tiene, ultima), flush=True)
    if not poner(py, ultima):
        poner(py, tiene or probada)
        print("NO SE PUDO instalar gflow %s: quedó %s. Seguir a mano y avisar a Jeis." % (ultima, instalada(py))); return 1
    comun.cambiar_modo(ultima, "gflow")
    print("GFLOW ACTUALIZADO a %s en esta máquina. Ahora repetir la tanda (flow.py). Si tampoco genera:  "
          "gflow_actualizar.py --volver  y seguir a mano. Avisar a Jeis cómo salió." % ultima)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
