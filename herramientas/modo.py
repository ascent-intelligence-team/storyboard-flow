# -*- coding: utf-8 -*-
"""Ver o cambiar el modo de esta máquina.

  <py> modo.py              dice el modo actual
  <py> modo.py manual       la persona genera las imágenes a mano en Flow (tarjetas para copiar)
  <py> modo.py automatico   Claude genera las imágenes solo en Flow (ventana visible)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun  # noqa: E402

NOMBRE = {"manual": "manual (generás vos en Flow con las tarjetas para copiar)",
          "flow": "automático (Claude genera solo en Flow, con la ventana visible)"}

if __name__ == "__main__":
    a = [x.lower() for x in sys.argv[1:]]
    if a:
        m = {"manual": "manual", "automatico": "flow", "automático": "flow", "auto": "flow", "flow": "flow"}.get(a[0])
        if not m:
            print(__doc__); sys.exit(5)
        comun.cambiar_modo(m)
        print("Modo cambiado: %s" % NOMBRE[m])
    else:
        print("Modo actual: %s" % NOMBRE[comun.config()["modo"]])
