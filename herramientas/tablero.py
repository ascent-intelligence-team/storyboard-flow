# -*- coding: utf-8 -*-
"""Tablero en vivo: sirve <carpeta> en http://localhost:<puerto>/ y reescribe index.html cada 2 s con
la referencia plano por plano (ref.json + plan.json) arriba y las imágenes/clips de Flow abajo, apenas llegan.
Uso: python tablero.py <carpeta> [puerto=8794]   (se deja corriendo en segundo plano)"""
import html, http.server, json, os, sys, threading, time, traceback
from functools import partial

D = os.path.abspath(sys.argv[1])
PUERTO = int(sys.argv[2]) if len(sys.argv) > 2 else 8794
CARPETAS = ("sb", "clips")


def leer(n):
    try:
        return json.load(open(os.path.join(D, n), encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return {}


def pagina():
    ref, plan = leer("ref.json"), leer("plan.json")
    decide = {str(p.get("n")): p for p in plan.get("planos", [])}
    filas = ""
    for p in ref.get("planos", []):
        d = decide.get(str(p["n"]), {})
        filas += ('<div class="c"><img src="%s"><b>%d · %.1f-%.1f s</b><i>%s</i><u>%s</u></div>'
                  % (p["cuadro"], p["n"], p["desde"], p["hasta"], html.escape(d.get("decision", "")), html.escape(d.get("guion", p.get("voz", "")))))
    fs = []
    for c in CARPETAS:
        if os.path.isdir(os.path.join(D, c)):
            fs += [c + "/" + f for f in os.listdir(os.path.join(D, c)) if f.lower().endswith((".jpg", ".png", ".mp4"))]
    fs.sort(key=lambda f: os.path.getmtime(os.path.join(D, f)))
    cards = ""
    for f in fs:
        nombre = html.escape(f.split("/")[-1])
        if f.endswith(".mp4"):
            cards += '<div class="c"><video src="%s" controls muted loop playsinline></video><i>%s</i></div>' % (f, nombre)
        else:
            cards += '<div class="c"><a href="%s" target="_blank"><img src="%s"></a><i>%s</i></div>' % (f, f, nombre)
    log = open(os.path.join(D, "log.txt"), encoding="utf-8").read()[-1500:] if os.path.exists(os.path.join(D, "log.txt")) else ""
    return ('<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="3"><title>Storyboard en vivo</title>'
            '<style>body{background:#111;color:#eee;font:14px system-ui;margin:16px}h2{font-size:16px;margin:18px 0 8px}'
            '.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:10px}.c img,.c video{width:100%;border-radius:8px}'
            '.c b,.c i,.c u{display:block;font-size:12px;text-decoration:none}.c i{color:#9c9}.c u{color:#bbb}'
            'pre{background:#000;padding:8px;font-size:12px;max-height:140px;overflow:auto}</style>'
            + ('<h2>Referencia · qué se copia y qué se adapta</h2><div class="g">%s</div>' % filas if filas else "")
            + '<h2>Storyboard · %d</h2><pre>%s</pre><div class="g">%s</div>' % (len(fs), html.escape(log), cards))


def escribir():
    while True:
        try:
            tmp = os.path.join(D, "index.tmp")
            open(tmp, "w", encoding="utf-8").write(pagina())
            os.replace(tmp, os.path.join(D, "index.html"))
        except Exception:  # noqa: BLE001
            open(os.path.join(D, "tablero.err"), "a").write(traceback.format_exc())
        time.sleep(2)


class Callado(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


threading.Thread(target=escribir, daemon=True).start()
print("tablero: http://localhost:%d/index.html" % PUERTO, flush=True)
http.server.ThreadingHTTPServer(("127.0.0.1", PUERTO), partial(Callado, directory=D)).serve_forever()
