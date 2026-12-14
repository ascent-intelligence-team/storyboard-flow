# -*- coding: utf-8 -*-
"""Arma y publica Director Ascent Manual (13-12 Jeis) a partir de esta skill (Director Ascent, la completa).

La manual es la MISMA skill para todo el equipo: arranca a mano, las imágenes pueden ir en automático con la cuenta
de cada editor (flow.py) y los videos son siempre a mano (sin pegador.py). Lleva su propio
SKILL.md, INSTALAR.md y guía (carpeta variante-manual/), y con el archivo VARIANTE = manual, que las herramientas
leen para arrancar en manual y usar su propio centro de control. Así hay un solo lugar donde se mantiene todo.

Uso (solo Jeis, desde la copia de mantenimiento, con los cambios de la completa ya commiteados):

  python publicar-manual.py            arma la copia en ~/.claude/director-ascent-manual-RESPALDO y la commitea
  python publicar-manual.py --push     además la sube a GitHub (las máquinas del equipo la reciben solas)
"""
import shutil, subprocess, sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
DESTINO = Path.home() / ".claude" / "director-ascent-manual-RESPALDO"
REMOTO = "https://github.com/ascent-intelligence-team/director-ascent-manual.git"
FUERA = {"herramientas/pegador.py", "publicar-manual.py", "MANTENER.md"}
TEXTO = {".md", ".py", ".ps1", ".sh", ".json", ".html", ".txt", ""}
CAMBIOS = [("github.com/ascent-intelligence-team/storyboard-flow", "github.com/ascent-intelligence-team/director-ascent-manual"),
           ("skills/storyboard-flow", "skills/director-ascent-manual"),
           ("skills\\storyboard-flow", "skills\\director-ascent-manual"),
           ("localhost:8794", "localhost:8795")]  # su propio centro de control (comun.config)


def git(*a, cwd=AQUI, check=True):
    r = subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    if check and r.returncode != 0:
        sys.exit("git %s: %s" % (" ".join(a), (r.stderr or r.stdout).strip()))
    return r.stdout.strip()


def main(args):
    if git("status", "--porcelain", "--untracked-files=no"):
        sys.exit("Primero commiteá los cambios de la completa: la manual se arma con lo commiteado.")
    if not (DESTINO / ".git").exists():
        DESTINO.mkdir(parents=True, exist_ok=True)
        if subprocess.run(["git", "clone", "-q", REMOTO, str(DESTINO)], capture_output=True).returncode != 0:
            git("init", "-q", "-b", "master", cwd=DESTINO)
            git("remote", "add", "origin", REMOTO, cwd=DESTINO)
    # si alguien corrió el doctor de la copia armada, le trabó el envío (no es mantenedor): acá se destraba
    git("remote", "set-url", "--push", "origin", REMOTO, cwd=DESTINO)
    for clave in ("user.name", "user.email"):  # firma igual que la completa
        valor = git("config", clave, check=False)
        if valor and not git("config", clave, cwd=DESTINO, check=False):
            git("config", clave, valor, cwd=DESTINO)
    for p in DESTINO.iterdir():  # todo de nuevo, menos la historia de git
        if p.name != ".git":
            shutil.rmtree(p) if p.is_dir() else p.unlink()
    archivos = [f for f in git("ls-files").splitlines() if f not in FUERA and not f.startswith("variante-manual/")]
    for rel in archivos:
        dst = DESTINO / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(AQUI / rel, dst)
    for src in (AQUI / "variante-manual").rglob("*"):
        if src.is_file():
            dst = DESTINO / src.relative_to(AQUI / "variante-manual")
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
    for f in DESTINO.rglob("*"):
        if f.is_file() and ".git" not in f.parts and f.suffix.lower() in TEXTO:
            try:
                s = f.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            n = s
            for a, b in CAMBIOS:
                n = n.replace(a, b)
            if n != s:
                f.write_text(n, encoding="utf-8", newline="")
    (DESTINO / "VARIANTE").write_text("manual\n", encoding="utf-8")
    version = (AQUI / "VERSION").read_text(encoding="utf-8").strip()
    git("add", "-A", cwd=DESTINO)
    if git("status", "--porcelain", cwd=DESTINO):
        git("commit", "-q", "-m", "Director Ascent Manual %s (desde la completa %s)" % (version, git("rev-parse", "--short", "HEAD")), cwd=DESTINO)
        print("armada: %s · versión %s" % (DESTINO, version))
    else:
        print("sin cambios: la manual ya estaba al día (%s)" % version)
    if "--push" in args:
        r = subprocess.run(["git", "push", "-q", "-u", "origin", "master"], cwd=DESTINO, capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit("no pude subirla: %s" % r.stderr.strip())
        print("publicada en %s" % REMOTO)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
