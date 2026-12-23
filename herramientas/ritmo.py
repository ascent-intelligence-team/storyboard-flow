# -*- coding: utf-8 -*-
"""¿Van a hablar FLUIDO los clips? Se corre ANTES de generar los videos (22-12 Jeis: son videos que venden, hablan
con ritmo de TikTok; lento solo si el guion lo pide).

  <python de la skill> ritmo.py <trabajo>     mira prompts.json: palabras y segundos de cada clip hablado

La cuenta: segundos = palabras ÷ ritmo, redondeado para arriba (mínimo 3). El ritmo es 3,5 palabras por segundo, o el
de la referencia (ref.json → «ritmo») si está entre 3,3 y 4,0. Si al clip le SOBRAN segundos, el video estira la frase
con pausas y habla lento (avisa por debajo de 2,7 palabras por segundo). Si le FALTAN, se come palabras.
No se miran: los clips de menos de 6 palabras (dos o tres palabras en una voz en off son otro caso) ni los que llevan
"ritmo": "lento" en prompts.json (cuando el guion pide hablar despacio).
Sale con 1 si hay algo para arreglar."""
import json
import math
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun  # noqa: E402

BASE, MINIMO = 3.5, 6


def palabras(s):
    s = unicodedata.normalize("NFD", s.lower())
    return re.findall(r"[a-zñ0-9]+", "".join(ch for ch in s if unicodedata.category(ch) != "Mn"))


def dialogo(texto):
    m = re.search(r"Dice SOLO este texto[^:]*:\s*[\"“«](.+?)[\"”»]\s*(?:\n|$)", texto or "", re.S)
    return m.group(1).strip() if m else ""


def ritmo_de(base):
    """El ritmo para este trabajo: el de la referencia si es de venta (3,3 a 4,0); si no, 3,5."""
    try:
        r = float(json.loads((Path(base) / "ref.json").read_text(encoding="utf-8")).get("ritmo") or 0)
    except (OSError, ValueError, TypeError):
        r = 0
    return min(4.0, max(3.3, r)) if r else BASE


def segundos_de(p):
    for v in (p.get("duracion"), p.get("segundos")):
        try:
            if v:
                return int(round(float(v)))
        except (TypeError, ValueError):
            pass
    m = re.search(r"(\d+)\s*(?:s\b|seg)", "%s %s" % (p.get("titulo", ""), (p.get("text") or "")[:300]))
    return int(m.group(1)) if m else 0


def mirar(base, p):
    """(palabras, segundos pedidos, segundos justos, problema o "") de un clip de prompts.json."""
    n = len(palabras(dialogo(p.get("text", ""))))
    seg = segundos_de(p)
    if n < MINIMO or not seg or str(p.get("ritmo", "")).lower() == "lento":
        return n, seg, 0, ""
    justo = max(3, math.ceil(n / ritmo_de(base)))
    if seg > justo and n / seg < 2.7:   # un segundo de aire no es lento: avisa recién por debajo de 2,7 por segundo
        return n, seg, justo, "va a hablar LENTO: %d palabras en %d s (%.1f por segundo). Pedir %d s" % (n, seg, n / seg, justo)
    if n / seg > 4.6:
        return n, seg, justo, "se va a COMER palabras: %d palabras en %d s. Pedir %d s" % (n, seg, justo)
    return n, seg, justo, ""


def revisar(base, solo=None):
    """Lista de (id, problema) de los clips hablados de prompts.json que no van a salir fluidos."""
    out = []
    for g in comun.leer_json(Path(base) / "prompts.json", {}).get("grupos", []):
        for p in g.get("prompts", []):
            if solo and str(p.get("id")) not in solo:
                continue
            pr = mirar(base, p)[3]
            if pr:
                out.append((str(p.get("id")), pr))
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(5)
    base = Path(sys.argv[1]).resolve()
    grupos = comun.leer_json(base / "prompts.json", {}).get("grupos", [])
    if not grupos:
        print("No hay prompts.json en %s" % base); sys.exit(5)
    print("Ritmo de este trabajo: %.1f palabras por segundo" % ritmo_de(base))
    mal = 0
    for g in grupos:
        for p in g.get("prompts", []):
            n, seg, justo, pr = mirar(base, p)
            if not n:
                continue
            if pr:
                mal += 1
            print("  %-10s %2d palabras · %2s s%s" % (p.get("id"), n, seg or "?", ("  ⚠ " + pr) if pr else
                                                     ("  (corto o lento a propósito: no se mira)" if not justo else "  ok")))
    print("ARREGLAR %d clip%s: cambiar los segundos en prompts.json (en «duracion» y en el texto del prompt). Si el guion pide "
          "hablar despacio en ese clip: \"ritmo\": \"lento\"." % (mal, "" if mal == 1 else "s") if mal else "TODOS FLUIDOS.")
    sys.exit(1 if mal else 0)
