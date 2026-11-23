# -*- coding: utf-8 -*-
"""Lo que la persona marcó en el tablero (seleccion.json), listo para actuar.

  <python de la skill> seleccion.py <trabajo>             muestra lo marcado: elegidas, repetir (con la nota) y descartadas
  <python de la skill> seleccion.py <trabajo> --aplicar   además ordena la carpeta:
        elegidas     -> se COPIAN a aprobadas/ (la original queda donde está)
        descartadas  -> se MUEVEN a _descarte/ (el tablero deja de mostrarlas; no se borra nada)
        repetir      -> se MUEVEN a _descarte/ y quedan anotadas en repetir.json (id + nota) para rehacer el prompt
     y vacía las marcas ya atendidas (las elegidas siguen marcadas)."""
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


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    base = Path(sys.argv[1]).resolve()
    s = comun.leer_json(base / "seleccion.json")
    eleg, rep, desc = s.get("elegidas", []), s.get("repetir", []), s.get("descartadas", [])
    if not (eleg or rep or desc):
        print("Nada marcado todavía en el tablero.")
        return 0
    print("ELEGIDAS (%d): %s" % (len(eleg), ", ".join(eleg) or "-"))
    print("REPETIR (%d):" % len(rep))
    for r in rep:
        print("  %s  [prompt %s]  → %s" % (r["archivo"], id_de(r["archivo"]), r.get("nota") or "(sin nota: preguntar qué cambiar)"))
    print("DESCARTADAS (%d): %s" % (len(desc), ", ".join(desc) or "-"))
    if "--aplicar" not in sys.argv:
        return 0
    for a in eleg:
        if (base / a).is_file() and Path(a).parent.name != "aprobadas":
            (base / "aprobadas").mkdir(exist_ok=True)
            shutil.copy2(base / a, base / "aprobadas" / Path(a).name)
    for a in desc:
        mover(base, a, "_descarte")
    pendientes = comun.leer_json(base / "repetir.json", [])
    for r in rep:
        mover(base, r["archivo"], "_descarte")
        pendientes.append({"id": id_de(r["archivo"]), "archivo": r["archivo"], "nota": r.get("nota", ""), "cuando": time.strftime("%Y-%m-%d %H:%M")})
    if rep:
        comun.guardar_json(base / "repetir.json", pendientes)
    comun.guardar_json(base / "seleccion.json", {"elegidas": eleg, "repetir": [], "descartadas": [],
                                                 "actualizado": time.strftime("%Y-%m-%d %H:%M:%S")})
    print("\nHECHO: %d copiadas a aprobadas/ · %d a _descarte/ · %d para rehacer (repetir.json)" % (len(eleg), len(desc) + len(rep), len(rep)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
