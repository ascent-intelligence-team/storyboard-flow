# -*- coding: utf-8 -*-
"""Tablero en vivo: sirve <carpeta> en http://localhost:<puerto>/ y reescribe index.html cada 2 s con
las imágenes y clips de Flow por carpeta (la más nueva primero) y la referencia plano por plano (ref.json + plan.json).
Clic en una imagen = pantalla completa (flechas para pasar, Esc o clic para cerrar).
Uso: python tablero.py <carpeta> [puerto=8794]   (se deja corriendo en segundo plano)"""
import html, http.server, json, os, sys, threading, time, traceback
from functools import partial

D = os.path.abspath(sys.argv[1])
PUERTO = int(sys.argv[2]) if len(sys.argv) > 2 else 8794
CARPETAS = ("creadora", "sb", "aprobadas", "popups", "clips")

CSS = """
body{background:#0e0e10;color:#eee;font:14px system-ui;margin:16px}
h2{font-size:16px;margin:22px 0 10px}
.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}
.c img,.c video{width:100%;border-radius:10px;display:block}
.c img.z{cursor:zoom-in}
.c b,.c i,.c u{display:block;font-size:12px;text-decoration:none;margin-top:4px}
.c i{color:#9c9;font-style:normal}.c u{color:#bbb}
pre{background:#000;padding:8px;font-size:12px;max-height:160px;overflow:auto}
#lb{display:none;position:fixed;inset:0;background:rgba(0,0,0,.93);z-index:9;align-items:center;justify-content:center;flex-direction:column}
#lb img{max-height:92vh;max-width:96vw;border-radius:10px}#lbn{color:#ccc;margin-top:8px}
"""

JS = """
const L=[...document.querySelectorAll('.c img.z')];let k=-1;
function ver(i){k=i;lbi.src=L[i].src;lbn.textContent=L[i].dataset.n;lb.style.display='flex'}
function cerrar(){lb.style.display='none'}
document.onkeydown=e=>{if(lb.style.display!='flex')return;
 if(e.key=='Escape')cerrar();if(e.key=='ArrowRight'&&k<L.length-1)ver(k+1);if(e.key=='ArrowLeft'&&k>0)ver(k-1)};
let h=null;setInterval(async()=>{if(lb.style.display=='flex')return;
 const t=await (await fetch(location.href,{cache:'no-store'})).text();if(h&&t!=h)location.reload();h=t},3000);
"""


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
                  % (p["cuadro"], p["n"], p["desde"], p["hasta"], html.escape(d.get("decision", "")),
                     html.escape(d.get("guion", p.get("voz", "")))))
    grupos = []
    for c in CARPETAS:
        d = os.path.join(D, c)
        if not os.path.isdir(d):
            continue
        fs = [c + "/" + f for f in os.listdir(d) if f.lower().endswith((".jpg", ".png", ".mp4"))]
        if fs:
            fs.sort(key=lambda f: -os.path.getmtime(os.path.join(D, f)))
            grupos.append((max(os.path.getmtime(os.path.join(D, f)) for f in fs), c, fs))
    grupos.sort(reverse=True)
    secciones, n_img = "", 0
    for _, c, fs in grupos:
        cards = ""
        for f in fs:
            nombre = html.escape(f.split("/")[-1])
            if f.endswith(".mp4"):
                cards += '<div class="c"><video src="%s" controls muted loop playsinline></video><i>%s</i></div>' % (f, nombre)
            else:
                cards += ('<div class="c"><img class="z" src="%s" data-n="%s" onclick="ver(%d)"><i>%s</i></div>'
                          % (f, nombre, n_img, nombre))
                n_img += 1
        secciones += '<h2>%s · %d</h2><div class="g">%s</div>' % (c, len(fs), cards)
    log = ""
    if os.path.exists(os.path.join(D, "log.txt")):
        log = open(os.path.join(D, "log.txt"), encoding="utf-8").read()[-1500:]
    return ('<!doctype html><meta charset="utf-8"><title>Storyboard en vivo</title><style>' + CSS + '</style>'
            + secciones
            + ('<h2>Referencia · qué se copia y qué se adapta</h2><div class="g">%s</div>' % filas if filas else "")
            + '<h2>log</h2><pre>%s</pre>' % html.escape(log)
            + '<div id="lb" onclick="cerrar()"><img id="lbi"><div id="lbn"></div></div>'
            + '<script>' + JS + '</script>')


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
