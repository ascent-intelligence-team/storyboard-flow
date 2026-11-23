# -*- coding: utf-8 -*-
"""Tablero de Ascent: una sola dirección (http://localhost:8794) para ver en vivo TODOS los trabajos de imágenes:
lo que va llegando de Flow, la referencia plano por plano, y elegir / pedir que se repita / descartar con un clic.

  <python> tablero.py <carpeta> [puerto]   anota la carpeta como trabajo actual y deja el tablero andando
                                           (si ya hay un tablero abierto, solo la anota y termina)
  <python> tablero.py --servir [puerto]    solo servir (así lo lanza el pegador)

Lo que la persona marca queda en <carpeta>/seleccion.json: Claude lo lee de ahí."""
import hashlib, http.server, json, mimetypes, os, re, struct, sys, threading, time, urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun  # noqa: E402

WEB = Path(__file__).resolve().parent / "tablero"
SALTAR = {"frames", "web", "__pycache__", "node_modules", ".git", "cache"}
FINALES = ("listo", "incompleta", "marcada", "sin_sesion", "ocupado", "error")
_dim, _candado = {}, threading.Lock()


def medidas(ruta, m):
    """Ancho y alto de un JPG o PNG leyendo solo la cabecera (sin abrir la imagen entera)."""
    k = (str(ruta), m)
    if k in _dim:
        return _dim[k]
    wh = None
    try:
        with open(ruta, "rb") as f:
            b = f.read(32)
            if b[:8] == b"\x89PNG\r\n\x1a\n":
                wh = struct.unpack(">II", b[16:24])
            elif b[:2] == b"\xff\xd8":
                f.seek(2)
                while True:
                    c = f.read(4)
                    if len(c) < 4 or c[0] != 0xFF:
                        break
                    largo = struct.unpack(">H", c[2:4])[0]
                    if 0xC0 <= c[1] <= 0xCF and c[1] not in (0xC4, 0xC8, 0xCC):
                        h, w = struct.unpack(">HH", f.read(5)[1:5])
                        wh = (w, h)
                        break
                    f.seek(largo - 2, 1)
    except (OSError, struct.error):
        pass
    with _candado:
        if len(_dim) > 20000:
            _dim.clear()
        _dim[k] = wh
    return wh


def trabajos():
    return [t for t in comun.leer_json(comun.LOCAL / "trabajos.json", []) if os.path.isdir(t.get("carpeta", ""))]


def carpeta_de(clave):
    for t in trabajos():
        if comun.clave(t["carpeta"]) == clave:
            return Path(t["carpeta"])
    return None


def prompts_de(base):
    """id -> {plano, texto} de todas las tandas (json con «prompts») de la carpeta."""
    out = {}
    for f in sorted(base.glob("*.json"), key=lambda p: p.stat().st_mtime):
        try:
            if f.stat().st_size > 2_000_000:
                continue
            d = comun.leer_json(f)
            for p in d.get("prompts", []) if isinstance(d, dict) else []:
                t = p.get("text") or json.dumps(p.get("json", {}), ensure_ascii=False, indent=1)
                out[str(p.get("id"))] = {"plano": p.get("plano"), "texto": t, "tanda": f.name, "refs": p.get("refs", d.get("refs", []))}
        except (OSError, AttributeError):
            continue
    return out


def id_de(nombre):
    return re.sub(r"_\d+$", "", Path(nombre).stem)


def secciones_de(base, plano_de):
    """Carpetas con imágenes o clips (hasta dos niveles), la más nueva primero."""
    dirs = []
    try:
        for d in base.iterdir():
            if d.is_dir() and d.name not in SALTAR and not d.name.startswith((".", "_")):
                dirs.append(d)
                try:
                    dirs += [s for s in d.iterdir() if s.is_dir() and s.name not in SALTAR and not s.name.startswith((".", "_"))]
                except OSError:
                    pass
    except OSError:
        return []
    out = []
    for d in [base] + dirs:
        arch = []
        try:
            for e in os.scandir(d):
                ext = os.path.splitext(e.name)[1].lower()
                if not e.is_file() or e.name.startswith(("_", ".")) or ext not in comun.IMAGEN + comun.VIDEO:
                    continue
                st = e.stat()
                rel = Path(e.path).relative_to(base).as_posix()
                a = {"n": e.name, "ruta": rel, "m": int(st.st_mtime), "id": id_de(e.name),
                     "tipo": "video" if ext in comun.VIDEO else "img"}
                if a["tipo"] == "img":
                    wh = medidas(e.path, a["m"])
                    if wh:
                        a["w"], a["h"] = wh
                pl = plano_de(a["id"])
                if pl is not None:
                    a["plano"] = pl
                arch.append(a)
                if len(arch) >= 600:
                    break
        except OSError:
            continue
        if arch:
            arch.sort(key=lambda a: (-a["m"], a["n"]))
            out.append({"carpeta": "" if d == base else d.relative_to(base).as_posix(), "archivos": arch, "m": arch[0]["m"]})
    out.sort(key=lambda s: (s["carpeta"] == "", -s["m"]))  # la raíz (referencias) siempre al final
    return out


def estado_de(base):
    ps = prompts_de(base)

    def plano_de(i):
        if i in ps and ps[i]["plano"] is not None:
            return ps[i]["plano"]
        m = re.match(r"^P(\d+)", i)
        return int(m.group(1)) if m else None

    titulo = next((t.get("titulo") for t in trabajos() if comun.clave(t["carpeta"]) == comun.clave(base) and t.get("titulo")), base.name)
    d = {"clave": comun.clave(base), "titulo": titulo, "carpeta": str(base), "version": comun.version(),
         "secciones": secciones_de(base, plano_de), "seleccion": comun.leer_json(base / "seleccion.json"),
         "prompts": sorted(ps)}
    tanda = comun.leer_json(base / "estado.json")
    if tanda:
        tanda["vivo"] = tanda.get("fase") not in FINALES and time.time() - tanda.get("actualizado", 0) < 45
        if tanda.get("fase") not in FINALES and not tanda["vivo"]:
            tanda["fase"], tanda["mensaje"] = "cortada", "La tanda se cortó (se cerró el proceso). Pedile a Claude que la relance: lo que ya llegó no se pierde."
        d["tanda"] = tanda
        if tanda.get("titulo"):
            d["titulo"] = tanda["titulo"]
    ref = comun.leer_json(base / "ref.json")
    if ref.get("planos"):
        plan = {str(p.get("n")): p for p in comun.leer_json(base / "plan.json").get("planos", [])}
        d["ref"] = [{"n": p["n"], "desde": p.get("desde"), "hasta": p.get("hasta"), "cuadro": p.get("cuadro"),
                     "voz": p.get("voz", ""), "decision": plan.get(str(p["n"]), {}).get("decision", ""),
                     "guion": plan.get(str(p["n"]), {}).get("guion", "")} for p in ref["planos"]]
    try:
        with open(base / "log.txt", encoding="utf-8", errors="replace") as f:
            f.seek(max(0, os.path.getsize(base / "log.txt") - 5000))
            d["log"] = f.read().splitlines()[-45:]
    except OSError:
        d["log"] = []
    crudo = json.dumps(d, sort_keys=True, ensure_ascii=False)
    d["firma"] = hashlib.sha1(re.sub(r'"actualizado": [0-9.]+', "", crudo).encode("utf-8")).hexdigest()[:12]
    return d


def marcar(base, archivo, estado, nota):
    """Una imagen tiene un solo estado: elegida, repetir (con nota), descartada o nada."""
    ruta = base / "seleccion.json"
    s = comun.leer_json(ruta)
    s.setdefault("elegidas", []), s.setdefault("repetir", []), s.setdefault("descartadas", [])
    s["elegidas"] = [a for a in s["elegidas"] if a != archivo]
    s["descartadas"] = [a for a in s["descartadas"] if a != archivo]
    s["repetir"] = [r for r in s["repetir"] if r.get("archivo") != archivo]
    if estado == "elegida":
        s["elegidas"].append(archivo)
    elif estado == "descartada":
        s["descartadas"].append(archivo)
    elif estado == "repetir":
        s["repetir"].append({"archivo": archivo, "nota": nota or ""})
    s["actualizado"] = time.strftime("%Y-%m-%d %H:%M:%S")
    comun.guardar_json(ruta, s)
    return s


def miniatura(base, rel, ancho):
    """Miniatura en caché (fuera de la carpeta del trabajo). Sin Pillow, devuelve el original."""
    src = (base / rel).resolve()
    try:
        from PIL import Image
    except ImportError:
        return src
    m = int(src.stat().st_mtime)
    dst = comun.LOCAL / "cache" / comun.clave(base) / ("%s-%d-%d.jpg" % (hashlib.sha1(rel.encode("utf-8")).hexdigest()[:16], m, ancho))
    if not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        try:
            with Image.open(src) as im:
                im = im.convert("RGB")
                im.thumbnail((ancho, ancho * 4))
                tmp = dst.with_name(dst.name + ".%d.tmp" % threading.get_ident())
                im.save(tmp, "JPEG", quality=84)
                os.replace(tmp, dst)
        except Exception:  # noqa: BLE001 - imagen a medio escribir o formato raro: va el original
            return src
    return dst


class Tablero(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _json(self, datos, codigo=200):
        cuerpo = json.dumps(datos, ensure_ascii=False).encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(cuerpo)

    def _archivo(self, ruta, cache=False):
        try:
            tam = os.path.getsize(ruta)
            f = open(ruta, "rb")
        except OSError:
            return self._json({"error": "no existe"}, 404)
        with f:
            ini, fin = 0, tam - 1
            rango = re.match(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
            if rango and (rango.group(1) or rango.group(2)):
                if rango.group(1):
                    ini = int(rango.group(1))
                    fin = min(int(rango.group(2)), tam - 1) if rango.group(2) else tam - 1
                else:
                    ini = max(0, tam - int(rango.group(2)))
                if ini > fin:
                    self.send_response(416)
                    self.send_header("Content-Range", "bytes */%d" % tam)
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return None
                self.send_response(206)
                self.send_header("Content-Range", "bytes %d-%d/%d" % (ini, fin, tam))
            else:
                self.send_response(200)
            self.send_header("Content-Type", mimetypes.guess_type(str(ruta))[0] or "application/octet-stream")
            self.send_header("Content-Length", str(fin - ini + 1))
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Cache-Control", "max-age=31536000, immutable" if cache else "no-store")
            self.end_headers()
            f.seek(ini)
            falta = fin - ini + 1
            try:
                while falta > 0:
                    b = f.read(min(1 << 16, falta))
                    if not b:
                        break
                    self.wfile.write(b)
                    falta -= len(b)
            except (ConnectionError, OSError):
                pass
        return None

    def _trabajo(self, q):
        base = carpeta_de(q.get("t", [""])[0])
        if base is None:
            self._json({"error": "trabajo desconocido"}, 404)
        return base

    def _dentro(self, base, rel):
        """La ruta pedida, solo si queda adentro de la carpeta del trabajo."""
        p = (base / urllib.parse.unquote(rel)).resolve()
        try:
            p.relative_to(base.resolve())
        except ValueError:
            return None
        return p if p.is_file() else None

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        try:
            if u.path in ("/", "/index.html"):
                return self._archivo(WEB / "index.html")
            if u.path.startswith("/static/"):
                p = (WEB / u.path[8:]).resolve()
                return self._archivo(p, cache=False) if WEB in p.parents else self._json({"error": "no"}, 404)
            if u.path == "/api/ping":
                return self._json({"tablero": comun.version()})
            if u.path == "/api/trabajos":
                return self._json([{"clave": comun.clave(t["carpeta"]), "titulo": t.get("titulo") or Path(t["carpeta"]).name,
                                    "carpeta": t["carpeta"], "visto": t.get("visto", 0)} for t in trabajos()])
            if u.path == "/api/estado":
                base = self._trabajo(q)
                if base is None:
                    return None
                d = estado_de(base)
                return self._json({"igual": True, "firma": d["firma"]} if q.get("v", [""])[0] == d["firma"] else d)
            if u.path == "/api/prompt":
                base = self._trabajo(q)
                if base is None:
                    return None
                return self._json(prompts_de(base).get(q.get("id", [""])[0], {}))
            m = re.match(r"^/(f|m)/([0-9a-f]{10})/(.+)$", u.path)
            if m:
                base = carpeta_de(m.group(2))
                p = self._dentro(base, m.group(3)) if base else None
                if p is None:
                    return self._json({"error": "no existe"}, 404)
                if m.group(1) == "m" and p.suffix.lower() in comun.IMAGEN:
                    ancho = max(120, min(1200, int(q.get("w", ["520"])[0])))
                    p = miniatura(base, p.relative_to(base.resolve()).as_posix(), ancho)
                return self._archivo(p, cache="m" in q)
            return self._json({"error": "no existe"}, 404)
        except (ConnectionError, BrokenPipeError):
            return None
        except Exception as e:  # noqa: BLE001
            try:
                return self._json({"error": str(e)[:200]}, 500)
            except Exception:  # noqa: BLE001
                return None

    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        try:
            # solo desde la propia página del tablero (nadie más puede escribir)
            origen = self.headers.get("Origin", "")
            if origen and urllib.parse.urlparse(origen).hostname not in ("localhost", "127.0.0.1"):
                return self._json({"error": "origen no permitido"}, 403)
            largo = int(self.headers.get("Content-Length", "0") or 0)
            cuerpo = json.loads(self.rfile.read(largo).decode("utf-8") or "{}") if 0 < largo < 100_000 else {}
            base = self._trabajo(q)
            if base is None:
                return None
            if u.path == "/api/seleccion":
                archivo = str(cuerpo.get("archivo", ""))
                if self._dentro(base, archivo) is None:
                    return self._json({"error": "no existe"}, 404)
                return self._json(marcar(base, archivo, cuerpo.get("estado", ""), str(cuerpo.get("nota", ""))[:500]))
            if u.path == "/api/limpiar":
                comun.guardar_json(base / "seleccion.json", {"elegidas": [], "repetir": [], "descartadas": [],
                                                             "actualizado": time.strftime("%Y-%m-%d %H:%M:%S")})
                return self._json({"ok": True})
            if u.path == "/api/abrir_carpeta":
                sub = self._carpeta_dentro(base, str(cuerpo.get("carpeta", "")))
                if os.name == "nt":
                    os.startfile(str(sub))  # noqa: S606 - abre el Explorador en la carpeta del trabajo
                else:
                    import subprocess
                    subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", str(sub)])
                return self._json({"ok": True})
            return self._json({"error": "no existe"}, 404)
        except Exception as e:  # noqa: BLE001
            return self._json({"error": str(e)[:200]}, 500)

    @staticmethod
    def _carpeta_dentro(base, rel):
        p = (base / rel).resolve()
        try:
            p.relative_to(base.resolve())
        except ValueError:
            return base
        return p if p.is_dir() else base


def servir(puerto):
    for p in range(puerto, puerto + 6):
        try:
            srv = http.server.ThreadingHTTPServer(("127.0.0.1", p), Tablero)
        except OSError:
            if comun.tablero_vivo(p):
                print("tablero: ya estaba abierto en http://localhost:%d" % p, flush=True)
                return 0
            continue
        srv.daemon_threads = True
        if p != puerto:  # el puerto de siempre estaba ocupado por otra cosa: se anota el nuevo
            c = comun.leer_json(comun.LOCAL / "config.json")
            c["puerto"] = p
            comun.guardar_json(comun.LOCAL / "config.json", c)
        print("tablero: http://localhost:%d" % p, flush=True)
        try:
            srv.serve_forever()
        except KeyboardInterrupt:
            pass
        return 0
    print("tablero: no hay un puerto libre entre %d y %d" % (puerto, puerto + 5), flush=True)
    return 1


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--servir"]
    solo_servir = "--servir" in sys.argv[1:]
    puerto = int(comun.config()["puerto"])
    if solo_servir:
        puerto = int(args[0]) if args else puerto
    else:
        if not args or not os.path.isdir(args[0]):
            print(__doc__)
            sys.exit(1)
        puerto = int(args[1]) if len(args) > 1 else puerto
        comun.registrar_trabajo(args[0])
        print("trabajo: http://localhost:%d/?t=%s" % (puerto, comun.clave(args[0])), flush=True)
        if comun.tablero_vivo(puerto):
            print("tablero: ya estaba abierto", flush=True)
            sys.exit(0)
    sys.exit(servir(puerto))
