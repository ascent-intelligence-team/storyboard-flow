# -*- coding: utf-8 -*-
"""Ver o cambiar el modo de esta máquina.

  <py> modo.py                        dice el modo actual, en una línea
  <py> modo.py manual                 TODO a mano: tarjetas para copiar (imágenes en Flow, creadora en Higgsfield)
  <py> modo.py semimanual             las IMÁGENES solas en Flow; la POLA MADRE (Higgsfield) y los videos, a mano
  <py> modo.py automatico             las IMÁGENES solas en Flow; Higgsfield queda como estaba
  <py> modo.py todo                   imágenes solas en Flow + la creadora con el conector de Higgsfield
  (valen también: «a mano», «semi», «semiautomatico», «auto», «full»)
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

PALABRAS = {  # lo que diga la persona → el modo (21-12 Jeis: cambiar de modo tiene que ser fácil)
    "manual": "manual", "mano": "manual", "a-mano": "manual", "amano": "manual",
    "semimanual": "semi", "semi-manual": "semi", "semi": "semi", "semiautomatico": "semi", "semi-automatico": "semi",
    "semiautomático": "semi", "semi-automático": "semi", "mixto": "semi",
    "automatico": "flow", "automático": "flow", "auto": "flow", "flow": "flow", "solo": "flow",
    "todo": "todo", "full": "todo", "completo": "todo", "todo-automatico": "todo", "todo-automático": "todo"}


def actual():
    """(clave, texto) del modo de esta máquina, en una de cuatro palabras."""
    c = comun.config()
    h = c.get("higgsfield", "manual")
    if c["modo"] != "flow":
        return "manual", "MANUAL · todo a mano: copiás y pegás desde el centro de control (imágenes en Flow, la creadora en Higgsfield, videos)"
    if h == "manual":
        return "semi", "SEMIMANUAL · las imágenes las genera Claude solo en Flow; la creadora (Higgsfield) y los videos, a mano"
    return "todo", "AUTOMÁTICO · Claude genera solo las imágenes (Flow) y la creadora (conector de Higgsfield); los videos, a mano"


def poner(m):
    """Cambia el modo. Devuelve el texto para decirle a la persona en una línea."""
    if m == "manual":
        comun.cambiar_modo("manual"); comun.cambiar_modo("manual", "higgsfield")
    elif m == "semi":
        comun.cambiar_modo("flow"); comun.cambiar_modo("manual", "higgsfield")
    elif m == "todo":
        comun.cambiar_modo("flow"); comun.cambiar_modo("conectado", "higgsfield")
    else:  # «automático» a secas: las imágenes solas; Higgsfield queda como estaba
        comun.cambiar_modo("flow")
    return actual()[1]


if __name__ == "__main__":
    a = [x.lower() for x in sys.argv[1:]]
    if a and a[0] == "modo":   # «modo.py modo semimanual» también vale
        a = a[1:]
    if a and a[0] == "higgsfield":
        h = {"manual": "manual", "mano": "manual", "conectado": "conectado", "mcp": "conectado"}.get(a[1] if len(a) > 1 else "")
        if not h:
            print(__doc__); sys.exit(5)
        comun.cambiar_modo(h, "higgsfield")
        print("Higgsfield: %s" % HIGGS[h])
        print("Modo: %s" % actual()[1])
    elif a:
        m = PALABRAS.get("-".join(a)) or PALABRAS.get(a[0])
        if not m:
            print("No conozco ese modo. Los modos son: manual · semimanual · automatico · todo\n" + __doc__); sys.exit(5)
        if m == "todo" and comun.variante() == "manual":
            m = "semi"   # en Director Ascent Manual la creadora va siempre a mano en Higgsfield
        print("Modo cambiado: %s" % poner(m))
        if m != "manual":
            import flow
            libres = [p for p in comun.perfiles() if flow.cuenta_lista(p)]
            if libres:
                print("Cuentas de Flow con sesión: %s" % ", ".join(comun.cuenta(p) for p in libres))
            else:
                print("FALTA UN PASO: ninguna cuenta inició sesión en Flow → Claude corre en segundo plano  cuentas.py entrar %s  "
                      "y la persona entra con su Gmail." % comun.perfiles()[0])
        print("El modo se puede cambiar cuando quiera, también a mitad de un trabajo (y desde el centro de control, arriba).")
        print("Si hay un trabajo empezado: lo que falta se sigue con el modo nuevo (a mano → manual.py prompts <tanda> <ids>; "
              "automático → flow.py <tanda> <ids>).")
    else:
        print("Modo actual: %s" % actual()[1])
        if comun.variante() == "manual":
            print("(Director Ascent Manual: los videos y la creadora siempre a mano; las imágenes pueden ir solas con «semimanual»)")
