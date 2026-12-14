# -*- coding: utf-8 -*-
"""Las cuentas de Google con las que Claude genera imágenes en Flow (14-12 Jeis: con varias, la tanda se reparte y se
generan a la vez; con 4 cuentas salen 2 storyboards en paralelo). Las imágenes con Nano Banana no gastan créditos.

  <py> cuentas.py                  lista las cuentas y cómo está cada una
  <py> cuentas.py agregar <nombre> suma una cuenta (nombre corto: cuenta2, maria…) y abre el inicio de sesión
  <py> cuentas.py entrar <nombre>  INICIAR SESIÓN: abre Chrome para que la persona entre con esa cuenta de Google y
                                   después abre Flow con ella (si pide «Crear con Google Flow», lo toca la persona).
                                   Claude lo corre en segundo plano y espera; la persona solo entra con su cuenta.
  <py> cuentas.py quitar <nombre>  la saca de la lista (no borra nada)
  <py> cuentas.py usar <N>         cuántas usa como mucho cada tanda (0 = todas las libres)
  <py> cuentas.py abrir <nombre>   abre Flow con esa cuenta, visible, para estrenarla: la PRIMERA vez que una cuenta usa
                                   Flow hay que tocar «Crear con Google Flow» y aceptar lo que pida (y, al subir la primera
                                   imagen, el aviso de derechos de uso). Lo hace la persona; después cierra la ventana.

La clave la escribe SIEMPRE la persona, en la ventana de Google que abre el comando de entrar. Claude nunca.
"""
import re, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun  # noqa: E402
import flow  # noqa: E402


def gflow():
    g = flow.gflow_exe() or "gflow"
    return '"%s"' % g if " " in g else g


def listar():
    c = comun.config()
    descansan = dict(comun.descanso())
    print("Cuentas de Flow en esta máquina (cada tanda usa %s):" % (
        "como mucho %d" % int(c["cuentas"]) if int(c.get("cuentas", 0) or 0) else "todas las libres"))
    for p in comun.perfiles():
        if not flow.cuenta_lista(p):
            estado = "FALTA INICIAR SESIÓN → Claude corre  cuentas.py entrar %s" % p
        elif flow.ocupada(p):
            estado = "generando una tanda ahora"
        elif p in descansan:
            estado = "descansando hasta las %s (Flow la marcó)" % time.strftime("%H:%M", time.localtime(descansan[p]))
        else:
            estado = "lista"
        print("  %-14s %s" % (p, estado))


def abrir(p):
    """Chrome visible con el perfil de esa cuenta, en Flow (el mismo Chrome y perfil que usa gflow)."""
    import subprocess
    if flow.ocupada(p):
        print("La cuenta «%s» está generando una tanda: esperar a que termine." % p); return 4
    try:
        from gflow_cli import auth
        from playwright.sync_api import sync_playwright
        pdir = auth.profile_dir(p)
        with sync_playwright() as pw:
            chrome = pw.chromium.executable_path
    except Exception as e:  # noqa: BLE001
        print("No pude abrir el Chrome de la skill (%s)." % str(e)[:120]); return 1
    if not Path(pdir).exists():
        print("La cuenta «%s» todavía no inició sesión. Primero:  cuentas.py entrar %s" % (p, p)); return 2
    subprocess.Popen([chrome, "--user-data-dir=%s" % pdir, "--profile-directory=Default", "--window-size=1280,900",
                      "https://flow.google.com/"])
    print("Abrí Flow con la cuenta «%s». La persona: 1) toca «Crear con Google Flow» y acepta lo que pida; 2) entra a un "
          "proyecto, sube una imagen cualquiera y acepta el aviso de derechos de uso (sale una sola vez); 3) cierra la "
          "ventana con la X. Después se repite la tanda." % p)
    return 0


def entrar(p):
    """Inicio de sesión de una cuenta: gflow abre Chrome, la persona entra con su cuenta (la clave la escribe ella)."""
    import subprocess
    if flow.ocupada(p):
        print("La cuenta «%s» está generando una tanda: esperar a que termine." % p); return 4
    print("Abrí Chrome para iniciar sesión con la cuenta «%s». La persona entra con esa cuenta de Google (la clave la "
          "escribe ella) hasta ver Flow. Espero…" % p, flush=True)
    try:
        r = subprocess.run([flow.gflow_exe() or "gflow", "auth", "login", "--profile", p], timeout=15 * 60)
    except subprocess.TimeoutExpired:
        print("Pasaron 15 minutos sin que terminara de entrar. Se puede volver a correr cuando la persona esté."); return 2
    if r.returncode != 0 or not flow.cuenta_lista(p):
        print("La cuenta «%s» no terminó de entrar. Volver a correr  cuentas.py entrar %s  cuando la persona esté." % (p, p))
        return 2
    print("La cuenta «%s» ya inició sesión." % p, flush=True)
    time.sleep(2)
    abrir(p)
    return 0


def guardar(lista):
    propio = comun.leer_json(comun.LOCAL / "config.json")
    propio["perfiles"] = lista
    if lista and propio.get("perfil") not in lista:
        propio["perfil"] = lista[0]
    comun.guardar_json(comun.LOCAL / "config.json", propio)


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        listar(); sys.exit(0)
    if a[0] == "agregar" and len(a) > 1:
        n = re.sub(r"[^a-z0-9_-]", "", a[1].lower())
        if not n:
            print("El nombre va en minúsculas, sin espacios (ej. cuenta2)."); sys.exit(5)
        lista = comun.perfiles()
        if n not in lista:
            lista.append(n); guardar(lista)
        print("Cuenta «%s» sumada." % n, flush=True)
        sys.exit(entrar(n))
    elif a[0] == "entrar" and len(a) > 1:
        sys.exit(entrar(a[1]))
    elif a[0] == "abrir" and len(a) > 1:
        sys.exit(abrir(a[1]))
    elif a[0] == "quitar" and len(a) > 1:
        lista = [p for p in comun.perfiles() if p != a[1]]
        if not lista:
            print("Tiene que quedar al menos una cuenta."); sys.exit(5)
        guardar(lista); print("Cuenta «%s» fuera de la lista." % a[1]); listar()
    elif a[0] == "usar" and len(a) > 1 and a[1].isdigit():
        comun.cambiar_modo(int(a[1]), "cuentas")
        print("Cada tanda usa %s." % ("todas las cuentas libres" if a[1] == "0" else "como mucho %s cuenta%s" % (a[1], "" if a[1] == "1" else "s")))
    else:
        print(__doc__); sys.exit(5)
