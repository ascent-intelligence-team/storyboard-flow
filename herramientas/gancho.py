# -*- coding: utf-8 -*-
"""El gancho de Claude Code (14-12 Jeis): que la skill se actualice y se acuerde SOLA, sin que nadie se lo pida al chat.

Claude Code lo corre por su cuenta (está en ~/.claude/settings.json, lo deja ahí `gancho.py --instalar`):
  · cada vez que la persona manda un mensaje: busca versión nueva (como mucho cada 10 min). Si la skill cambió desde que
    ESE chat la leyó, le avisa al chat que vuelva a leer SKILL.md y REGLAS.md antes de responder. Así un chat abierto
    desde ayer trabaja con la versión de hoy.
  · cuando el chat se resume (chat largo): le pasa las notas del trabajo (notas.md) y le pide releer la ficha y las
    reglas. Así no se «olvida» de las correcciones ni de lo que ya se probó.
Solo habla en los chats que usan esta skill; en los demás no dice nada.

  <py> gancho.py --instalar   lo deja configurado en Claude Code (lo corre actualizar.py solo; no toca otros ganchos)
  <py> gancho.py --quitar     lo saca
"""
import json, os, subprocess, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun  # noqa: E402

SKILL, LOCAL = comun.SKILL, comun.LOCAL
H = Path(__file__).resolve().parent
SESIONES = LOCAL / "sesiones"


def ajustes():
    base = os.environ.get("CLAUDE_CONFIG_DIR") or str(Path.home() / ".claude")
    return Path(base) / "settings.json"


def comando():
    return '"%s" "%s"' % (Path(sys.executable).as_posix(), (H / "gancho.py").as_posix())


def es_mio(h):
    c = str(h.get("command", "")).replace("\\", "/")
    return "gancho.py" in c and SKILL.as_posix() in c


def instalar(quitar=False):
    ruta = ajustes()
    try:
        cfg = json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else {}
    except Exception:  # noqa: BLE001  un settings.json roto no se toca
        print("gancho: no pude leer %s; no lo toco." % ruta)
        return 1
    antes = json.dumps(cfg.get("hooks", {}), sort_keys=True)
    ganchos = cfg.setdefault("hooks", {})
    for evento in ("UserPromptSubmit", "SessionStart"):
        grupos = []
        for g in ganchos.get(evento, []) or []:
            hs = [h for h in g.get("hooks", []) if not es_mio(h)]
            if hs:
                grupos.append(dict(g, hooks=hs))
        if not quitar:
            nuevo = {"hooks": [{"type": "command", "command": comando(), "timeout": 60}]}
            if evento == "SessionStart":
                nuevo["matcher"] = "compact"
            grupos.append(nuevo)
        if grupos:
            ganchos[evento] = grupos
        else:
            ganchos.pop(evento, None)
    if not ganchos:
        cfg.pop("hooks", None)
    if json.dumps(cfg.get("hooks", {}), sort_keys=True) == antes:
        return 0
    ruta.parent.mkdir(parents=True, exist_ok=True)
    tmp = ruta.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, ruta)
    print("gancho: %s en %s" % ("quitado" if quitar else "listo (la skill se actualiza y se acuerda sola)", ruta))
    return 0


def usa_la_skill(entrada, desde=0):
    """¿Este chat usó esta skill? (busca su carpeta en la conversación, desde el byte `desde`). Devuelve (sí/no, hasta)."""
    t = entrada.get("transcript_path")
    if not t or not Path(t).exists():
        return False, 0
    marca = SKILL.name.encode()
    try:
        with open(t, "rb") as f:
            f.seek(desde)
            for linea in f:
                if marca in linea:
                    return True, 0
            return False, f.tell()
    except OSError:
        return False, desde


def decir(evento, texto):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": evento, "additionalContext": texto}}, ensure_ascii=False))


def buscar_version():
    sello = LOCAL / "ultima-busqueda.txt"
    if sello.exists() and time.time() - sello.stat().st_mtime < 10 * 60:
        return ""
    try:
        r = subprocess.run([sys.executable, str(H / "actualizar.py"), "--rapido"], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=50)
        return r.stdout
    except Exception:  # noqa: BLE001
        return ""


def al_mensaje(entrada):
    salida = buscar_version()
    v = comun.version()
    SESIONES.mkdir(parents=True, exist_ok=True)
    marca = SESIONES / ("%s.txt" % "".join(ch for ch in str(entrada.get("session_id", "x")) if ch.isalnum() or ch in "-_"))
    vista = marca.read_text(encoding="utf-8").strip() if marca.exists() else ""
    if vista == v:
        return
    if vista.startswith("no:"):  # chat que todavía no usaba la skill: se mira solo lo nuevo de la conversación
        usa, hasta = usa_la_skill(entrada, int(vista[3:] or 0))
        marca.write_text(v if usa else "no:%d" % hasta, encoding="utf-8")
        return  # si la empezó a usar recién, la acaba de leer: no hace falta avisar
    usa, hasta = usa_la_skill(entrada)
    if not usa:
        marca.write_text("no:%d" % hasta, encoding="utf-8")
        return
    marca.write_text(v, encoding="utf-8")
    novedades = ""
    if "ACTUALIZADA" in salida:
        novedades = salida.split("ACTUALIZADA", 1)[1].split("Antes de seguir")[0].strip()
    decir("UserPromptSubmit",
          "[%s %s] La skill que usa este chat está en la versión %s%s. ANTES de responder: volvé a leer %s y %s "
          "(y %s si existe) y trabajá con esta versión; si es útil, contale a la persona en una línea qué cambió. "
          "Si hay un trabajo en curso, leé también su ficha.md y notas.md.%s"
          % (SKILL.name, v, v, "" if not vista else " (este chat había leído la %s)" % vista,
             SKILL / "SKILL.md", SKILL / "REGLAS.md", LOCAL / "REGLAS.md", ("\nNovedades:\n" + novedades[:1500]) if novedades else ""))


def trabajo_del_chat(entrada):
    """La carpeta del trabajo de este chat: la más reciente de las registradas que aparezca en la conversación."""
    try:
        texto = Path(entrada.get("transcript_path", "")).read_text(encoding="utf-8", errors="replace")
    except OSError:
        texto = ""
    texto = texto.replace("\\\\", "/").replace("\\", "/").lower()
    trabajos = [t for t in comun.leer_json(LOCAL / "trabajos.json", []) if isinstance(t, dict) and t.get("carpeta")]
    trabajos.sort(key=lambda t: -float(t.get("visto", 0) or 0))
    for t in trabajos:
        c = Path(t["carpeta"])
        if c.exists() and c.as_posix().lower() in texto:
            return c
    cwd = Path(entrada.get("cwd", "") or ".")
    for t in trabajos:
        c = Path(t["carpeta"])
        if c.exists() and (c == cwd or cwd in c.parents):
            return c
    return None


def al_resumir(entrada):
    if not usa_la_skill(entrada)[0]:
        return
    c = trabajo_del_chat(entrada)
    partes = ["[%s] Este chat se acaba de resumir y en el resumen se pierden detalles (correcciones de calidad, qué modelo "
              "y resolución se venían usando, qué ya se probó). ANTES de seguir: volvé a leer %s, %s y %s"
              % (SKILL.name, SKILL / "SKILL.md", SKILL / "REGLAS.md", LOCAL / "REGLAS.md")]
    if c:
        partes[0] += ", y del trabajo en curso (%s) ficha.md y notas.md. Nada de lo que está en las notas es nuevo." % c
        todas = [c / "notas.md"] if (c / "notas.md").exists() else []
        try:   # trabajos con varios guiones adentro (G1, G2, G3): cada uno tiene sus notas
            todas += sorted((n for n in c.glob("*/notas.md")), key=lambda n: -n.stat().st_mtime)[:4]
        except OSError:
            pass
        for notas in todas:
            t = notas.read_text(encoding="utf-8", errors="replace")
            partes.append("%s (lo que ya se decidió y corrigió):\n%s" % (notas, t if len(t) < 4000 else "…" + t[-4000:]))
        if not todas:
            partes.append("Ese trabajo todavía no tiene notas.md: crealo ya con lo que sepas que se decidió (correcciones, "
                          "modelos, cuentas, en qué va) y seguí anotando cada decisión apenas pase.")
    else:
        partes[0] += ", y la ficha.md y notas.md del trabajo en curso."
    decir("SessionStart", "\n\n".join(partes))


def limpiar():
    try:
        for f in SESIONES.glob("*.txt"):
            if time.time() - f.stat().st_mtime > 30 * 86400:
                f.unlink()
    except OSError:
        pass


def main():
    if "--instalar" in sys.argv:
        return instalar()
    if "--quitar" in sys.argv:
        return instalar(quitar=True)
    try:
        entrada = json.loads(sys.stdin.read() or "{}")
    except Exception:  # noqa: BLE001
        return 0
    try:
        ev = entrada.get("hook_event_name")
        if ev == "UserPromptSubmit":
            al_mensaje(entrada)
            limpiar()
        elif ev == "SessionStart" and entrada.get("source") == "compact":
            al_resumir(entrada)
    except Exception:  # noqa: BLE001  el gancho nunca frena el chat
        pass
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
