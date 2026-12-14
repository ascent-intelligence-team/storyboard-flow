# -*- coding: utf-8 -*-
"""Actualizador de storyboard-flow: baja la versión nueva de la skill SIN perder lo tuyo.

  <python de la skill> actualizar.py            busca y aplica la versión nueva
  <python de la skill> actualizar.py --rapido   lo mismo, pero como mucho una vez cada 10 minutos (cada vez que se usa la skill)
  <python de la skill> actualizar.py --ver      solo dice si hay versión nueva, sin tocar nada

Lo tuyo vive en local/ (reglas propias, configuración, recetas propias) y una actualización NUNCA lo toca.
Si editaste un archivo de la skill, se guarda una copia en local/respaldo/<fecha>/ antes de actualizar.
Códigos de salida: 0 todo bien · 10 hay que correr el instalador (cambió la versión de gflow que pide la skill)."""
import importlib.metadata, re, shutil, subprocess, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun  # noqa: E402

SKILL, LOCAL = comun.SKILL, comun.LOCAL
H = Path(__file__).resolve().parent


def git(*a, t=40):
    try:
        return subprocess.run(["git", "-C", str(SKILL)] + list(a), capture_output=True, text=True, timeout=t,
                              encoding="utf-8", errors="replace")
    except (OSError, subprocess.TimeoutExpired) as e:
        return subprocess.CompletedProcess(a, 1, "", str(e))


def numero(v):
    return tuple(int(x) for x in re.findall(r"\d+", v)[:3]) or (0,)


def novedades(desde):
    """Lo que cambió en las versiones posteriores a «desde», según CAMBIOS.md."""
    try:
        texto = (SKILL / "CAMBIOS.md").read_text(encoding="utf-8")
    except OSError:
        return ""
    out = []
    for bloque in re.split(r"(?m)^## ", texto)[1:]:
        if numero(bloque.split("\n", 1)[0]) > numero(desde):
            out.append("## " + bloque.strip())
    return "\n\n".join(out)


def pin():
    """¿El gflow instalado es el que pide la skill?"""
    pide = comun.gflow_pedido()
    try:
        tiene = importlib.metadata.version("gflow-cli")
    except importlib.metadata.PackageNotFoundError:
        tiene = None
    if pide and tiene != pide:
        inst = "powershell -ExecutionPolicy Bypass -File \"%s\"" % (H / "instalar.ps1") if sys.platform == "win32" else "sh \"%s\"" % (H / "instalar.sh")
        print("REINSTALAR: está gflow %s y la skill pide %s. Correr:  %s" % (tiene or "sin instalar", pide, inst))
        return 10
    return 0


def main():
    args = sys.argv[1:]
    sello = LOCAL / "ultima-busqueda.txt"
    LOCAL.mkdir(parents=True, exist_ok=True)
    v0 = comun.version()
    if "--rapido" in args and sello.exists() and time.time() - sello.stat().st_mtime < 10 * 60:  # 3.0.8: cada 10 min (antes 12 h)
        print("storyboard-flow %s (ya se buscó versión nueva hace %.0f min)" % (v0, (time.time() - sello.stat().st_mtime) / 60))
        return pin()
    if not (SKILL / ".git").exists() or not shutil.which("git"):
        print("storyboard-flow %s: la skill no vino de GitHub, no se actualiza sola." % v0)
        return pin()
    # 25-11: la skill se mudó a la organización. GitHub redirige la dirección vieja, pero se deja apuntando a la nueva.
    url = git("remote", "get-url", "origin").stdout.strip()
    if "intelligenceascent/storyboard-flow" in url:
        git("remote", "set-url", "origin", url.replace("intelligenceascent/storyboard-flow", "ascent-intelligence-team/storyboard-flow"))
    if git("fetch", "-q", "origin", t=30).returncode != 0:
        print("storyboard-flow %s: no pude buscar versión nueva (sin conexión). Sigo con esta." % v0)
        return pin()
    sello.write_text(time.strftime("%Y-%m-%d %H:%M"), encoding="utf-8")
    rama = git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip() or "master"
    arriba = "origin/" + rama
    detras = int(git("rev-list", "--count", "HEAD..%s" % arriba).stdout.strip() or 0)
    delante = int(git("rev-list", "--count", "%s..HEAD" % arriba).stdout.strip() or 0)
    sucios = [l[3:].strip().strip('"') for l in git("status", "--porcelain", "--untracked-files=no").stdout.splitlines() if l.strip()]
    if detras == 0:
        print("storyboard-flow %s: al día." % v0)
        return pin()
    if "--ver" in args:
        print("HAY VERSIÓN NUEVA (%d cambios). Para aplicarla: actualizar.py" % detras)
        return 0
    if comun.config().get("mantenedor"):
        if sucios or delante:
            print("MANTENEDOR: hay cambios locales sin publicar (%d archivos, %d commits). No toco nada." % (len(sucios), delante))
            return 0
        git("merge", "--ff-only", "-q", arriba)
    else:
        respaldo = LOCAL / "respaldo" / time.strftime("%Y-%m-%d_%H%M")
        if sucios:  # la persona editó archivos de la skill: copia aparte antes de tocar nada
            for rel in sucios:
                src = SKILL / rel
                if src.is_file():
                    (respaldo / rel).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src, respaldo / rel)
            git("stash", "push", "-q")
        if delante:
            respaldo.mkdir(parents=True, exist_ok=True)
            (respaldo / "commits-locales.patch").write_text(git("format-patch", "--stdout", "%s..HEAD" % arriba).stdout, encoding="utf-8")
            git("reset", "--hard", "-q", arriba)
        elif git("merge", "--ff-only", "-q", arriba).returncode != 0:
            git("reset", "--hard", "-q", arriba)
        pisados = False
        if sucios and git("stash", "pop", "-q").returncode != 0:  # lo tuyo choca con la versión nueva: gana la nueva
            git("reset", "--hard", "-q")
            git("stash", "drop", "-q")
            pisados = True
        if sucios or delante:
            print("TUS CAMBIOS a %s quedaron guardados en %s" % (", ".join(sucios) or "la skill", respaldo))
            print("  " + ("La versión nueva los reemplazó: si los querés, pasalos a local/REGLAS.md o pedile a Jeis que los sume."
                          if pisados or delante else "Se volvieron a aplicar encima de la versión nueva."))
    v1 = comun.version()
    print("ACTUALIZADA: %s → %s" % (v0, v1))
    n = novedades(v0)
    if n:
        print(n)
    try:  # el centro de control abierto pasa a la versión nueva (con el código recién bajado)
        subprocess.run([sys.executable, str(H / "tablero.py"), "--reiniciar"], timeout=25)
    except Exception:  # noqa: BLE001
        pass
    print("\nAntes de seguir, volver a leer SKILL.md y REGLAS.md (cambiaron).")
    return pin()


if __name__ == "__main__":
    try:  # 3.3.2: el gancho de Claude Code (que cada chat se actualice y se acuerde solo) queda puesto en cada máquina
        import gancho
        gancho.instalar()
    except Exception:  # noqa: BLE001
        pass
    sys.exit(main())
