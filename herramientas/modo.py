# -*- coding: utf-8 -*-
"""Ver o cambiar el modo de esta máquina.

  <py> modo.py                        dice el modo actual (imágenes y Higgsfield)
  <py> modo.py manual                 la persona genera las imágenes a mano en Flow (tarjetas para copiar)
  <py> modo.py automatico             Claude genera las imágenes solo en Flow (solo en Director Ascent, la completa)
  <py> modo.py higgsfield manual      la POLA MADRE es una tarjeta para generar a mano en Higgsfield (Soul)
  <py> modo.py higgsfield conectado   Claude la genera con el conector de Higgsfield
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun  # noqa: E402

NOMBRE = {"manual": "manual (generás vos en Flow con las tarjetas para copiar)",
          "flow": "automático (Claude genera solo en Flow, con la ventana visible)"}
HIGGS = {"manual": "a mano (tarjeta para copiar en Higgsfield → Soul)",
         "conectado": "conectado (Claude genera la creadora con el conector de Higgsfield)"}

if __name__ == "__main__":
    a = [x.lower() for x in sys.argv[1:]]
    if a and a[0] == "higgsfield":
        h = {"manual": "manual", "conectado": "conectado", "mcp": "conectado"}.get(a[1] if len(a) > 1 else "")
        if not h:
            print(__doc__); sys.exit(5)
        comun.cambiar_modo(h, "higgsfield")
        print("Higgsfield: %s" % HIGGS[h])
    elif a:
        m = {"manual": "manual", "automatico": "flow", "automático": "flow", "auto": "flow", "flow": "flow"}.get(a[0])
        if not m:
            print(__doc__); sys.exit(5)
        if m == "flow" and comun.variante() == "manual":
            print("NO DISPONIBLE: esta es Director Ascent Manual, que genera todo a mano. El modo automático está en "
                  "Director Ascent (la completa) y lo habilita Jeis.")
            sys.exit(4)
        comun.cambiar_modo(m)
        print("Modo cambiado: %s" % NOMBRE[m])
    else:
        c = comun.config()
        print("Modo actual: %s" % NOMBRE[c["modo"]])
        print("Higgsfield: %s" % HIGGS.get(c.get("higgsfield"), c.get("higgsfield")))
        if comun.variante() == "manual":
            print("(Director Ascent Manual: sin modo automático)")
