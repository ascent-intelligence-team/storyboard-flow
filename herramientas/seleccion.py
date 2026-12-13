# -*- coding: utf-8 -*-
"""Lo que la persona marcó en el centro de control (seleccion.json), listo para actuar.

  <python de la skill> seleccion.py <trabajo>             muestra lo marcado: elegidas, cambios pedidos (con la nota) y descartadas
  <python de la skill> seleccion.py <trabajo> --aplicar   además ordena la carpeta:
        elegidas     -> se COPIAN a aprobadas/ (la original queda donde está)
        descartadas  -> se MUEVEN a _descarte/ (dejan de verse; no se borra nada)
        cambios      -> se MUEVEN a _descarte/ y quedan anotados en repetir.json (id + nota) para rehacer el prompt
     y vacía las marcas ya atendidas (las elegidas siguen marcadas).

El botón «Guardar elegidas» del centro de control hace lo mismo con elegidas y descartadas; los cambios pedidos
los deja para Claude."""
import re, shutil, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun  # noqa: E402


def id_de(archivo):
    return re.sub(r"_\d+$", "", Path(archivo).stem)


def mover(base, rel, destino):
    src = base / rel
    if not src.is_file():
        return False
    dst = base / destino / Path(rel).name
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        dst = dst.with_name("%s-%s%s" % (dst.stem, time.strftime("%H%M%S"), dst.suffix))
    shutil.move(str(src), str(dst))
    return True


def aplicar(base, con_cambios=True):
    """Ordena la carpeta según lo marcado. Devuelve cuántas copió a aprobadas/, cuántas sacó de la vista y cuántas hay para rehacer."""
    base = Path(base)
    s = comun.leer_json(base / "seleccion.json")
    eleg, rep, desc = s.get("elegidas", []), s.get("repetir", []), s.get("descartadas", [])
    copiadas = 0
    for a in eleg:
        if (base / a).is_file() and Path(a).parent.name != "aprobadas":
            (base / "aprobadas").mkdir(exist_ok=True)
            shutil.copy2(base / a, base / "aprobadas" / Path(a).name)
            copiadas += 1
    fuera = sum(1 for a in desc if mover(base, a, "_descarte"))
    if con_cambios and rep:
        pendientes = comun.leer_json(base / "repetir.json", [])
        for r in rep:
            fuera += 1 if mover(base, r["archivo"], "_descarte") else 0
            pendientes.append({"id": id_de(r["archivo"]), "archivo": r["archivo"], "nota": r.get("nota", ""), "cuando": time.strftime("%Y-%m-%d %H:%M")})
        comun.guardar_json(base / "repetir.json", pendientes)
    comun.guardar_json(base / "seleccion.json", {"elegidas": eleg, "repetir": [] if con_cambios else rep, "descartadas": [],
                                                 "actualizado": time.strftime("%Y-%m-%d %H:%M:%S")})
    return {"aprobadas": copiadas, "descarte": fuera, "rehacer": len(rep)}


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    base = Path(sys.argv[1]).resolve()
    s = comun.leer_json(base / "seleccion.json")
    eleg, rep, desc = s.get("elegidas", []), s.get("repetir", []), s.get("descartadas", [])
    ya = comun.leer_json(base / "repetir.json", [])
    if not (eleg or rep or desc or ya):
        print("Nada marcado todavía en el centro de control.")
        return 0
    print("ELEGIDAS (%d): %s" % (len(eleg), ", ".join(eleg) or "-"))
    print("CAMBIOS PEDIDOS (%d):" % len(rep))
    for r in rep:
        print("  %s  [prompt %s]  → %s" % (r["archivo"], id_de(r["archivo"]), r.get("nota") or "(sin nota: preguntar qué cambiar)"))
    print("DESCARTADAS (%d): %s" % (len(desc), ", ".join(desc) or "-"))
    if ya:
        print("YA ANOTADOS PARA REHACER en repetir.json (%d): %s" % (len(ya), "; ".join("%s → %s" % (x["id"], x.get("nota") or "sin nota") for x in ya[-12:])))
    if "--aplicar" not in sys.argv:
        return 0
    r = aplicar(base)
    print("\nHECHO: %d copiadas a aprobadas/ · %d a _descarte/ · %d para rehacer (repetir.json)" % (r["aprobadas"], r["descarte"], r["rehacer"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
