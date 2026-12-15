# -*- coding: utf-8 -*-
"""Ver o cambiar el modo de esta máquina.

  <py> modo.py                        dice el modo actual (imágenes y Higgsfield)
  <py> modo.py manual                 la persona genera las imágenes a mano en Flow (tarjetas para copiar)
  <py> modo.py automatico             Claude genera las IMÁGENES solo en Flow, con la cuenta de Google de la persona
  <py> modo.py semimanual             lo mismo que automatico + Higgsfield a mano: imágenes solas en Flow; la POLA MADRE
                                      (Higgsfield) y los videos, a mano con tarjetas (14-12 Jeis)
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
    elif a and a[0] in ("semimanual", "semi-manual", "semi"):
        comun.cambiar_modo("flow")
        comun.cambiar_modo("manual", "higgsfield")
        print("Modo cambiado: SEMIMANUAL · las imágenes las genera Claude solo en Flow; la POLA MADRE (Higgsfield) y los "
              "videos los generás vos con las tarjetas.")
        print("Falta un paso si la cuenta no inició sesión en Flow: doctor.py --sesion  (y si falta: cuentas.py entrar <cuenta>).")
    elif a:
        m = {"manual": "manual", "automatico": "flow", "automático": "flow", "auto": "flow", "flow": "flow"}.get(a[0])
        if not m:
            print(__doc__); sys.exit(5)
        comun.cambiar_modo(m)
        print("Modo cambiado: %s" % NOMBRE[m])
        if m == "flow":
            print("Solo las IMÁGENES son automáticas; los videos se siguen generando a mano con las tarjetas.")
            print("Falta un paso: que la persona entre a Flow con SU cuenta de Google en el perfil de la skill.")
            print("Correr  doctor.py --sesion  : dice si ya entró o el comando que tiene que correr ella.")
            print("Si un día Flow cambia y deja de generar, la skill avisa y se sigue a mano (modo.py manual).")
    else:
        c = comun.config()
        semi = c["modo"] == "flow" and c.get("higgsfield", "manual") == "manual"
        print("Modo actual: %s" % ("SEMIMANUAL (imágenes solas en Flow; Higgsfield y videos a mano)" if semi else NOMBRE[c["modo"]]))
        print("Higgsfield: %s" % HIGGS.get(c.get("higgsfield"), c.get("higgsfield")))
        if comun.variante() == "manual":
            print("(Director Ascent Manual: los videos siempre a mano; las imágenes pueden pasar a automático con «modo.py automatico»)")
