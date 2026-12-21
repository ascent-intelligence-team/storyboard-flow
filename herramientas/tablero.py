# -*- coding: utf-8 -*-
"""Centro de control de Ascent: una sola dirección (http://localhost:8794) con TODOS los trabajos de imágenes.
Muestra lo que va llegando de Flow en vivo y la referencia plano por plano, y deja elegir, pedir un cambio,
pedir otra toma igual, descartar y guardar las elegidas sin salir de la página.

  <python> tablero.py <carpeta>            suma la carpeta como trabajo y dejal centro de control andando
                                           (si ya hay una abierta, solo la suma)
  <python> tablero.py --servir [puerto]    solo servir (así la lanza el pegador)
  <python> tablero.py --reiniciar          si está abierta, la reinicia con la versión nueva (lo hace el actualizador)

Lo que la persona marca queda en <carpeta>/seleccion.json: Claude lo lee de ahí (seleccion.py)."""
import hashlib, http.server, json, mimetypes, os, re, shutil, struct, subprocess, sys, threading, time, urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun  # noqa: E402
import seleccion  # noqa: E402

AQUI = Path(__file__).resolve().parent
WEB = AQUI / "tablero"
SALTAR = {"frames", "web", "__pycache__", "node_modules", ".git", "cache", "aprobadas", "entrantes"}  # aprobadas: copias de las elegidas (ya se ven en «Elegidas»)
FINALES = ("listo", "incompleta", "marcada", "sin_sesion", "ocupado", "error")
_dim, _res, _candado = {}, {}, threading.Lock()
_marcas = threading.Lock()  # la selección se lee, cambia y guarda de a una
COLA = {}   # clave del trabajo -> {"tandas": {archivo de tanda: [ids]}, "ultimo": cuándo se pidió la última toma}
SRV = None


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


def anotados():
    """Todos los trabajos anotados, se vea o no su carpeta ahora. Es la lista que se guarda: nunca se guarda la
    filtrada, para que un disco desconectado o una carpeta que no se ve un momento no borre trabajos."""
    return [t for t in comun.leer_json(comun.LOCAL / "trabajos.json", []) if isinstance(t, dict) and t.get("carpeta")]


def trabajos():
    """Los trabajos que se muestran: los anotados cuya carpeta existe ahora."""
    return [t for t in anotados() if os.path.isdir(t["carpeta"])]


def guardar_trabajos(lista):
    comun.guardar_json(comun.LOCAL / "trabajos.json", lista)


def carpeta_de(clave):
    for t in trabajos():
        if comun.clave(t["carpeta"]) == clave:
            return Path(t["carpeta"])
    return None


def tanda_de(base):
    """El estado de la última tanda de ese trabajo, con «vivo» calculado."""
    t = comun.leer_json(base / "estado.json")
    if t:
        t["vivo"] = t.get("fase") not in FINALES and time.time() - t.get("actualizado", 0) < 45
        if t.get("fase") not in FINALES and not t["vivo"]:
            t["fase"] = "cortada"
            t["mensaje"] = "La tanda se cortó (se cerró el proceso). Pedile a Claude que la relance: lo que ya llegó no se pierde."
    return t


def alguna_viva():
    return any(tanda_de(Path(t["carpeta"])).get("vivo") for t in trabajos())


def prompts_de(base):
    """id -> {plano, texto, tanda, refs} de todas las tandas (json con «prompts») de la carpeta."""
    out = {}
    try:
        archivos = sorted(base.glob("*.json"), key=lambda p: p.stat().st_mtime)
    except OSError:
        return out
    for f in archivos:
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


def secciones_de(base, plano_de, orden=None):
    """Carpetas con imágenes (hasta dos niveles), la más nueva primero; DENTRO de cada carpeta, las imágenes en el orden
    del storyboard (21-12 Jeis), no por hora de llegada. Los videos no se muestran: esto es solo de imágenes."""
    orden = orden or {}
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
                if not e.is_file() or e.name.startswith(("_", ".")) or ext not in comun.IMAGEN:
                    continue
                st = e.stat()
                rel = Path(e.path).relative_to(base).as_posix()
                a = {"n": e.name, "ruta": rel, "m": int(st.st_mtime), "id": id_de(e.name), "tipo": "img"}
                wh = medidas(e.path, a["m"])
                if wh:
                    a["w"], a["h"] = wh
                pl = plano_de(a["id"])
                if pl is not None:
                    a["plano"] = pl
                if a["id"] in orden:
                    a["o"] = orden[a["id"]]
                arch.append(a)
                if len(arch) >= 600:
                    break
        except OSError:
            continue
        if arch:
            arch.sort(key=lambda a: (a.get("o", 10 ** 6), comun.natural(a["n"])))
            out.append({"carpeta": "" if d == base else d.relative_to(base).as_posix(), "archivos": arch,
                        "m": max(a["m"] for a in arch)})
    out.sort(key=lambda s: (s["carpeta"] == "", -s["m"]))  # la raíz (referencias) siempre al final
    return out


ARCHIVOS = {"prompts": "prompts.json", "tarjetas": "tarjetas.json"}  # tarjetas = imágenes para generar a mano (modo manual)


def prompts_copiar(base, resumen=False, archivo="prompts.json"):
    """prompts.json del trabajo: los prompts que la persona va a pegar A MANO (por ejemplo los de video), agrupados,
    cada uno con su imagen y con lo que ya copió o ya hizo. None si el trabajo no tiene."""
    ruta = base / archivo
    if not ruta.is_file():
        return None
    d = comun.leer_json(ruta)
    if not isinstance(d, dict):
        return None
    est = comun.leer_json(base / archivo.replace(".json", "_estado.json"))
    if not isinstance(est, dict):
        est = {}
    out = {"titulo": d.get("titulo", ""), "nota": d.get("nota", ""), "grupos": [], "total": 0, "hechos": 0,
           "corregidos": 0, "m": ruta.stat().st_mtime_ns // 1000000}
    for g, prompts in _grupos_copiar(d):
        lista = []
        for i, p in prompts:
            e = est.get(i) if isinstance(est.get(i), dict) else {}
            texto = _texto_prompt(p)
            # Si el prompt cambió después de copiarlo o de marcarlo hecho, lo anotado era de la versión anterior:
            # vuelve a quedar pendiente y se muestra como «Corregido».
            corregido = bool(e.get("huella")) and e["huella"] != _huella(texto)
            hecho = bool(e.get("hecho")) and not corregido
            out["total"] += 1
            out["hechos"] += 1 if hecho else 0
            out["corregidos"] += 1 if corregido else 0
            if resumen:
                continue
            cuerpo = p.get("json", {})
            item = {"id": i, "titulo": p.get("titulo", ""), "nota": p.get("nota", ""), "modelo": p.get("modelo", ""),
                    "duracion": p.get("duracion"), "copiado": bool(e.get("copiado")) and not corregido, "hecho": hecho,
                    "corregido": corregido, "texto": texto,
                    "bonito": p["text"] if "text" in p else json.dumps(cuerpo, ensure_ascii=False, indent=2),
                    "dialogo": cuerpo.get("dialogo", "") if isinstance(cuerpo, dict) else ""}
            img = p.get("imagen")
            if img and (base / img).is_file():
                item["imagen"], item["im"] = Path(img).as_posix(), int((base / img).stat().st_mtime)
            item["refs"] = [{"ruta": Path(x).as_posix(), "m": int((base / x).stat().st_mtime)}
                            for x in p.get("refs", []) if isinstance(x, str) and (base / x).is_file()]
            item["donde"] = p.get("donde", "flow")  # flow | higgsfield (dónde se genera a mano)
            if archivo == "tarjetas.json":  # lo que ya bajó el editor para esa tarjeta (modo manual)
                item["fotos"] = [{"ruta": "sb/" + f.name, "m": int(f.stat().st_mtime)}
                                 for f in sorted((base / "sb").glob(i + "_*.jpg")) if f.stem.rsplit("_", 1)[0] == i]
            else:  # los clips que el editor ya soltó en el centro de control (videos/<id>.mp4)
                item["clips"] = [f.name for f in sorted((base / "videos").glob(i + "*"))
                                 if f.suffix.lower() in VIDEO and (f.stem == i or f.stem.rsplit("_", 1)[0] == i)]
            lista.append(item)
        if not resumen:
            out["grupos"].append({"nombre": g.get("nombre", ""), "nota": g.get("nota", ""), "prompts": lista})
    return out


def _grupos_copiar(d):
    """Los grupos de un prompts.json con cada prompt ya identificado: [(grupo, [(id, prompt), …]), …].
    El id es el que escribió Claude o, si falta, el número de orden."""
    grupos = d.get("grupos") or [{"nombre": "", "prompts": d.get("prompts", [])}]
    out, n = [], 0
    for g in grupos if isinstance(grupos, list) else []:
        if not isinstance(g, dict):
            continue
        lista = []
        for p in g.get("prompts") or []:
            if isinstance(p, dict):
                n += 1
                lista.append((str(p.get("id") or n), p))
        out.append((g, lista))
    return out


def _texto_prompt(p):
    """Lo que copia el botón: el `text` tal cual, o el `json` en una sola línea."""
    return str(p["text"]) if "text" in p else json.dumps(p.get("json", {}), ensure_ascii=False)


def _huella(texto):
    return hashlib.sha1(texto.encode("utf-8")).hexdigest()[:10]


def revisar_prompts(base):
    """(cuántos prompts, problemas) de un prompts.json; (None, []) si el trabajo no tiene.
    Son los problemas que la página no puede arreglar sola: se le avisan a Claude cuando suma el trabajo."""
    ruta = Path(base) / "prompts.json"
    if not ruta.is_file():
        return None, []
    d = comun.leer_json(ruta, "ilegible")
    if not isinstance(d, dict):
        return 0, ["prompts.json no se puede leer: no es un JSON válido (revisar comas y comillas)"]
    vistos, avisos, total = set(), [], 0
    for _, prompts in _grupos_copiar(d):
        for i, p in prompts:
            total += 1
            if i in vistos:
                avisos.append("el id «%s» está repetido: cada prompt necesita un id distinto" % i)
            vistos.add(i)
            if "text" not in p and not p.get("json"):
                avisos.append("«%s» no tiene prompt (falta `json` o `text`)" % i)
            if not p.get("titulo"):
                avisos.append("«%s» no tiene `titulo`" % i)
            img = p.get("imagen")
            if img and not (Path(base) / img).is_file():
                avisos.append("«%s»: la imagen %s no existe en el trabajo" % (i, img))
    if not total:
        avisos.append("prompts.json no tiene ningún prompt")
    return total, avisos


VIDEO = {".mp4", ".mov", ".webm", ".m4v"}


def subir(base, i, archivo, nombre, flujo, largo):
    """La persona pegó o soltó en el centro de control lo que generó a mano (13-12 Jeis: sin pasar por Descargas).
    Tarjeta de imagen → <sb>/<ID>_<n>.jpg, elegida (copia en aprobadas/) y tarjeta hecha.
    Prompt de video → videos/<ID>.mp4 (o <ID>_2.mp4…) y prompt hecho."""
    import io
    i = re.sub(r"[^\w\-]", "", str(i))[:40]
    if not i:
        return {"error": "falta la tarjeta"}
    ext = Path(nombre or "").suffix.lower()
    if archivo == "tarjetas.json":
        if largo > 60_000_000:
            return {"error": "la imagen es demasiado grande"}
        try:
            from PIL import Image
            im = Image.open(io.BytesIO(flujo.read(largo)))
            im = im.convert("RGB")
        except Exception:  # noqa: BLE001
            return {"error": "eso no es una imagen"}
        out_rel = (comun.leer_json(base / "tanda.json", {}) or {}).get("out", "sb")
        out = base / out_rel
        out.mkdir(exist_ok=True)
        k = 1
        while (out / ("%s_%d.jpg" % (i, k))).exists() or (base / "aprobadas" / ("%s_%d.jpg" % (i, k))).exists():
            k += 1  # tampoco pisa una aprobada con el mismo nombre
        dst = out / ("%s_%d.jpg" % (i, k))
        im.save(dst, "JPEG", quality=92)
        rel = "%s/%s" % (out_rel, dst.name)
        marcar(base, rel, "elegida", "")
        marcar_prompt(base, i, hecho=True, archivo="tarjetas.json")
        return {"ok": True, "ruta": rel, "nombre": dst.stem}
    if ext not in VIDEO:
        return {"error": "acá van los videos (.mp4)"}
    d = base / "videos"
    d.mkdir(exist_ok=True)
    dst, k = d / (i + ext), 2
    while dst.exists():
        dst, k = d / ("%s_%d%s" % (i, k, ext)), k + 1
    falta = largo
    with open(dst, "wb") as f:
        while falta > 0:
            b = flujo.read(min(1 << 20, falta))
            if not b:
                break
            f.write(b)
            falta -= len(b)
    marcar_prompt(base, i, hecho=True, archivo="prompts.json")
    return {"ok": True, "ruta": "videos/" + dst.name, "nombre": dst.stem}


def carpeta_descargas():
    """La carpeta que mira el centro de control: la que eligió la persona (local/config.json «descargas») o Descargas."""
    c = comun.config().get("descargas")
    if c and os.path.isdir(c):
        return Path(c)
    import manual
    return manual.carpeta_descargas()


def descargas_nuevas(desde):
    """Imágenes y videos que aparecieron en la carpeta de descargas después de `desde` (14-12 Jeis: en Flow no se
    puede «copiar imagen», hay que descargar; el centro de control toma sola cada descarga para la tarjeta abierta)."""
    d, ahora, out = carpeta_descargas(), time.time(), []
    if desde is not None and d.is_dir():
        for f in d.iterdir():
            ext = f.suffix.lower()
            if ext not in comun.IMAGEN and ext not in VIDEO:
                continue
            try:
                st = f.stat()
            except OSError:
                continue
            m = max(st.st_mtime, st.st_ctime)   # en Windows ctime = cuándo se creó (cuándo se bajó)
            if m > desde and ahora - st.st_mtime > 0.7 and st.st_size > 0:
                out.append({"nombre": f.name, "m": m, "tipo": "imagen" if ext in comun.IMAGEN else "video"})
    return {"carpeta": str(d), "ahora": ahora, "mover": bool(comun.config().get("descargas_mover")),
            "archivos": sorted(out, key=lambda x: x["m"])}


def tomar_descarga(base, nombre, i, archivo):
    f = carpeta_descargas() / Path(str(nombre)).name
    if not f.is_file():
        return {"error": "ese archivo ya no está en la carpeta de descargas"}
    with open(f, "rb") as flujo:
        r = subir(base, i, archivo, f.name, flujo, f.stat().st_size)
    if "error" not in r and comun.config().get("descargas_mover"):   # «mover»: Descargas no se llena con cientos de archivos
        try:
            f.unlink()
        except OSError:
            pass
    return r


def quitar_traida(base, rel):
    """Saca una imagen o un clip que entró a la tarjeta equivocada (lo de Descargas no se toca)."""
    p = (base / rel).resolve()
    if p.parent.name not in ("sb", "videos") or base.resolve() not in p.parents or not p.is_file():
        return {"error": "no se puede quitar eso"}
    i = p.stem.rsplit("_", 1)[0] if p.parent.name == "sb" or "_" in p.stem else p.stem
    if p.parent.name == "sb":
        marcar(base, "sb/" + p.name, "", "")
        p.unlink()
        if not list((base / "sb").glob(i + "_*.jpg")):
            marcar_prompt(base, i, hecho=False, archivo="tarjetas.json")
    else:
        p.unlink()
        if not [x for x in (base / "videos").glob(i + "*") if x.suffix.lower() in VIDEO]:
            marcar_prompt(base, i, hecho=False, archivo="prompts.json")
    return {"ok": True}


def marcar_prompt(base, i, copiado=None, hecho=None, archivo="prompts.json"):
    """Anota que un prompt se copió o que su clip ya está hecho, con la huella del texto en ese momento: si después
    Claude lo corrige, la huella deja de coincidir y el prompt vuelve a quedar pendiente (ver prompts_copiar)."""
    ruta, i = base / archivo.replace(".json", "_estado.json"), str(i)
    d = comun.leer_json(base / archivo)
    textos = {k: _texto_prompt(p) for _, ps in _grupos_copiar(d) for k, p in ps} if isinstance(d, dict) else {}
    huella = _huella(textos[i]) if i in textos else None
    with _marcas:
        est = comun.leer_json(ruta)
        if not isinstance(est, dict):
            est = {}
        e = est[i] if isinstance(est.get(i), dict) else {}
        est[i] = e
        if huella and e.get("huella") and e["huella"] != huella:
            e.pop("hecho", None)        # lo marcado era de la versión anterior del prompt
        if copiado:
            e["copiado"] = time.strftime("%Y-%m-%d %H:%M")
        if hecho is not None:
            e["hecho"] = bool(hecho)
        if huella and (copiado or hecho):
            e["huella"] = huella
        comun.guardar_json(ruta, est)
    return e


def nombre_de(reg, tanda, base):
    """El nombre que le puso la persona > el título de la última tanda > el anotado > la carpeta."""
    return reg.get("nombre") or tanda.get("titulo") or reg.get("titulo") or base.name


def descanso():
    """Si TODOS los perfiles están descansando por una marca de Flow: hasta cuándo. Si no, None."""
    todos = comun.perfiles()
    marcados = comun.descanso(todos)
    if todos and len(marcados) == len(todos):
        return {"hasta": min(t for _, t in marcados), "perfiles": [p for p, _ in marcados]}
    return None


def resumen_de(t):
    """Lo que muestra la tarjeta de un trabajo en el inicio (con un caché corto: se pide seguido)."""
    base = Path(t["carpeta"])
    k = comun.clave(base)
    c = _res.get(k)
    if c and time.time() - c[0] < 2.5:
        return c[1]
    secs = secciones_de(base, lambda i: None)
    arch = [a for s in secs for a in s["archivos"]]
    portada = sorted([a for s in secs if s["carpeta"] for a in s["archivos"]] or arch, key=lambda a: -a["m"])[:4]
    copiar = prompts_copiar(base, resumen=True)
    tanda = tanda_de(base)
    sel = comun.leer_json(base / "seleccion.json")
    r = {"clave": k, "titulo": nombre_de(t, tanda, base), "carpeta": str(base), "imagenes": len(arch), "prompts": copiar["total"] if copiar else 0, "prompts_hechos": copiar["hechos"] if copiar else 0,
         "portada": [{"ruta": a["ruta"], "m": a["m"]} for a in portada], "vivo": bool(tanda.get("vivo")),
         "listos": sum(1 for p in tanda.get("prompts", []) if p.get("llegaron")), "total": len(tanda.get("prompts", [])),
         "elegidas": len(sel.get("elegidas", [])), "cambios": len(sel.get("repetir", [])),
         "actividad": max([a["m"] for a in arch] + [int(t.get("visto", 0))])}
    _res[k] = (time.time(), r)
    return r


def _modo3():
    try:
        import modo
        return modo.actual()[0]
    except Exception:  # noqa: BLE001
        return "manual"


def cambiar_modo(base, cual):
    """El botón de modo del centro de control (21-12 Jeis: cambiar de modo, fácil). Al pasar a «a mano» con un trabajo
    empezado, deja las tarjetas de lo que todavía no tiene imagen, para seguir ahí mismo."""
    import modo
    if cual not in ("manual", "semi", "todo"):
        return {"error": "modo desconocido"}
    if cual == "todo" and comun.variante() == "manual":
        cual = "semi"
    texto = modo.poner(cual)
    out = {"ok": True, "modo3": modo.actual()[0], "texto": texto, "tarjetas": 0}
    tanda = base / "tanda.json" if base else None
    if cual == "manual" and tanda and tanda.is_file():
        try:
            cfg = comun.leer_json(tanda)
            sb = base / cfg.get("out", "sb")
            faltan = [str(p["id"]) for p in cfg.get("prompts", []) if isinstance(p, dict) and p.get("id") is not None
                      and not any(f.stem.rsplit("_", 1)[0] == str(p["id"]) for f in sb.glob(str(p["id"]) + "_*"))]
            if faltan:
                import contextlib, io, manual
                with contextlib.redirect_stdout(io.StringIO()):
                    manual.cmd_prompts(str(tanda), set(faltan))
                out["tarjetas"] = len(faltan)
        except Exception as e:  # noqa: BLE001
            out["aviso"] = str(e)[:120]
    return out


def estado_de(base):
    ps = prompts_de(base)

    def plano_de(i):
        if i in ps and ps[i]["plano"] is not None:
            return ps[i]["plano"]
        m = re.match(r"^P(\d+)", i)
        return int(m.group(1)) if m else None

    k = comun.clave(base)
    reg = next((t for t in trabajos() if comun.clave(t["carpeta"]) == k), {})
    tanda = tanda_de(base)
    orden = comun.orden_tanda(base)
    d = {"clave": k, "titulo": nombre_de(reg, tanda, base), "carpeta": str(base), "version": comun.version(),
         "secciones": secciones_de(base, plano_de, orden), "orden": orden, "seleccion": comun.leer_json(base / "seleccion.json"),
         "prompts": sorted(ps), "cola": sorted({i for ids in COLA.get(k, {}).get("tandas", {}).values() for i in ids}),
         "descanso": descanso(), "por_rehacer": len(comun.leer_json(base / "repetir.json", [])),
         "copiar": prompts_copiar(base, resumen=True), "tarjetas": prompts_copiar(base, True, "tarjetas.json"),
         "modo": comun.config().get("modo", "manual"), "modo3": _modo3(), "variante": comun.variante()}
    if tanda:
        d["tanda"] = tanda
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
    """Una imagen tiene un solo estado: elegida, repetir (cambio pedido, con nota), descartada o nada."""
    ruta = base / "seleccion.json"
    with _marcas:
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
        # 25-11 Jeis: sin botón «Guardar elegidas». Elegir (✓ o E) la copia al instante a aprobadas/; sacarla la borra
        # de ahí (solo la copia: la original nunca se toca).
        src, apr = base / archivo, base / "aprobadas" / Path(archivo).name
        if Path(archivo).parent.name != "aprobadas":
            try:
                if estado == "elegida" and src.is_file():
                    apr.parent.mkdir(exist_ok=True)
                    shutil.copy2(src, apr)
                elif estado != "elegida" and apr.is_file() and src.is_file() and apr.stat().st_size == src.stat().st_size:
                    apr.unlink()
            except OSError:
                pass
    return s


def miniatura(base, rel, ancho):
    """Miniatura en caché (fuera de la carpeta del trabajo). Sin Pillow, devuelve el original."""
    src = (base / rel).resolve()
    try:
        from PIL import Image
    except ImportError:
        return src
    m = int(src.stat().st_mtime)
    dst = comun.cache_dir() / comun.clave(base) / ("%s-%d-%d.jpg" % (hashlib.sha1(rel.encode("utf-8")).hexdigest()[:16], m, ancho))
    if dst.exists():
        try:
            os.utime(dst)  # se sigue usando: no se limpia
        except OSError:
            pass
    else:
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


def mostrar_en_carpeta(ruta):
    """Abre el explorador de archivos con ese archivo (o esa carpeta) a la vista."""
    ruta = Path(ruta)
    if os.name == "nt":
        if ruta.is_dir():
            os.startfile(str(ruta))  # noqa: S606
        else:
            subprocess.Popen(["explorer", "/select,", str(ruta)])
    elif sys.platform == "darwin":
        subprocess.Popen(["open", str(ruta)] if ruta.is_dir() else ["open", "-R", str(ruta)])
    else:
        subprocess.Popen(["xdg-open", str(ruta if ruta.is_dir() else ruta.parent)])


def encolar_toma(base, archivo):
    """Pide otra toma del mismo prompt. Se juntan las que se piden seguidas y salen en una sola tanda."""
    i = id_de(archivo)
    p = prompts_de(base).get(i)
    if not p:
        return "No encontré el prompt de esa imagen: pedile el cambio a Claude."
    if comun.leer_json(base / "estado.json", {}).get("motor") == "higgsfield" or comun.config().get("modo", "manual") != "flow":
        # Modo manual o Higgsfield: la toma queda anotada y Claude la suma cuando la persona dice «listo».
        ruta = base / "otra_toma.json"
        ids = comun.leer_json(ruta, [])
        if i not in ids:
            ids.append(i)
            comun.guardar_json(ruta, ids)
        return ""
    c = COLA.setdefault(comun.clave(base), {"tandas": {}, "ultimo": 0})
    ids = c["tandas"].setdefault(p["tanda"], [])
    if i not in ids:
        ids.append(i)
    c["ultimo"] = time.time()
    return ""


def despachar():
    """Lanza de a una las tandas de «otra toma» que hay en cola (nunca dos pegadores juntos)."""
    while True:
        time.sleep(1.5)
        try:
            if not COLA or descanso() or alguna_viva():
                continue
            for k, c in list(COLA.items()):
                if time.time() - c["ultimo"] < 6:  # por si la persona sigue marcando
                    continue
                base = carpeta_de(k)
                if base is None or not c["tandas"]:
                    COLA.pop(k, None)
                    continue
                tanda, ids = next(iter(c["tandas"].items()))
                del c["tandas"][tanda]
                if not c["tandas"]:
                    COLA.pop(k, None)
                comun.suelto([comun.python_skill(), str(AQUI / "flow.py"), str(base / tanda)] + ids)
                time.sleep(4)  # el pegador escribe su estado enseguida: desde ahí cuenta como «viva»
                break
        except Exception:  # noqa: BLE001 - la cola nunca tira abajo el centro de control
            pass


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

    def _propio(self):
        """Solo se atiende si piden a localhost/127.0.0.1 (corta el DNS rebinding: otra web apuntando su dominio acá)."""
        h = (self.headers.get("Host") or "").rsplit(":", 1)[0].strip("[]").lower()
        if h in ("localhost", "127.0.0.1", "::1"):
            return True
        self._json({"error": "pedido de otro sitio"}, 403)
        return False

    def _trabajo(self, q):
        base = carpeta_de(q.get("t", [""])[0])
        if base is None:
            self._json({"error": "trabajo desconocido"}, 404)
        return base

    @staticmethod
    def _dentro(base, rel, carpeta=False):
        """La ruta pedida, solo si queda adentro de la carpeta del trabajo."""
        p = (base / urllib.parse.unquote(rel)).resolve()
        try:
            p.relative_to(base.resolve())
        except ValueError:
            return None
        return p if (p.is_dir() if carpeta else p.is_file()) else None

    def do_GET(self):
        if not self._propio():
            return
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        try:
            if u.path in ("/", "/index.html"):
                return self._archivo(WEB / "index.html")
            if u.path.startswith("/static/"):
                p = (WEB / u.path[8:]).resolve()
                return self._archivo(p) if WEB in p.parents else self._json({"error": "no"}, 404)
            if u.path == "/api/ping":
                return self._json({"tablero": comun.version()})
            if u.path == "/api/trabajos":
                lista = sorted((resumen_de(t) for t in trabajos()), key=lambda r: -r["actividad"])
                return self._json({"trabajos": lista, "version": comun.version(), "descanso": descanso()})
            if u.path == "/api/estado":
                base = self._trabajo(q)
                if base is None:
                    return None
                d = estado_de(base)
                return self._json({"igual": True, "firma": d["firma"]} if q.get("v", [""])[0] == d["firma"] else d)
            if u.path == "/api/prompts":
                base = self._trabajo(q)
                if base is None:
                    return None
                arch = ARCHIVOS.get(q.get("archivo", ["prompts"])[0], "prompts.json")
                return self._json(prompts_copiar(base, archivo=arch) or {"grupos": [], "total": 0, "hechos": 0})
            if u.path == "/api/descargas":
                if self._trabajo(q) is None:
                    return
                v = q.get("desde", [""])[0]
                return self._json(descargas_nuevas(float(v) if v else None))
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
        if not self._propio():
            return
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        try:
            # solo desde la propia página del centro de control (ninguna otra web puede escribir)
            origen = urllib.parse.urlparse(self.headers.get("Origin", "")).hostname or ""
            if self.headers.get("Origin") and not (origen in ("localhost", "127.0.0.1") or origen.endswith(".localhost")):
                return self._json({"error": "origen no permitido"}, 403)
            largo = int(self.headers.get("Content-Length", "0") or 0)
            if u.path == "/api/subir":  # el cuerpo es el archivo crudo, no JSON
                base = self._trabajo(q)
                if base is None:
                    return None
                if largo <= 0 or largo > 2_000_000_000:
                    return self._json({"error": "archivo vacío o enorme"}, 400)
                r = subir(base, q.get("id", [""])[0], ARCHIVOS.get(q.get("archivo", ["tarjetas"])[0], "tarjetas.json"),
                          q.get("nombre", [""])[0], self.rfile, largo)
                return self._json(r, 400 if "error" in r else 200)
            cuerpo = json.loads(self.rfile.read(largo).decode("utf-8") or "{}") if 0 < largo < 100_000 else {}
            if u.path == "/api/salir":  # la versión nueva le pide a la vieja que se cierre
                self._json({"ok": True})
                threading.Thread(target=SRV.shutdown, daemon=True).start()
                return None
            if u.path == "/api/agregar":
                carpeta = str(cuerpo.get("carpeta", "")).strip().strip('"')
                if not carpeta or not os.path.isdir(carpeta):
                    return self._json({"error": "Esa carpeta no existe en esta computadora."}, 400)
                comun.registrar_trabajo(carpeta)
                return self._json({"ok": True, "clave": comun.clave(carpeta)})
            base = self._trabajo(q)
            if base is None:
                return None
            k = comun.clave(base)
            if u.path == "/api/seleccion":
                archivo = str(cuerpo.get("archivo", ""))
                if self._dentro(base, archivo) is None:
                    return self._json({"error": "no existe"}, 404)
                return self._json(marcar(base, archivo, cuerpo.get("estado", ""), str(cuerpo.get("nota", ""))[:500]))
            if u.path == "/api/limpiar":
                for a in list(comun.leer_json(base / "seleccion.json").get("elegidas", [])):
                    marcar(base, a, "", "")          # saca también sus copias de aprobadas/
                with _marcas:
                    comun.guardar_json(base / "seleccion.json", {"elegidas": [], "repetir": [], "descartadas": [],
                                                                 "actualizado": time.strftime("%Y-%m-%d %H:%M:%S")})
                return self._json({"ok": True})
            if u.path == "/api/guardar":  # elegidas a aprobadas/, descartadas fuera de la vista; los cambios quedan para Claude
                with _marcas:
                    return self._json(dict(seleccion.aplicar(base, con_cambios=False), ok=True))
            if u.path == "/api/otra_toma":
                archivo = str(cuerpo.get("archivo", ""))
                if self._dentro(base, archivo) is None:
                    return self._json({"error": "no existe"}, 404)
                error = encolar_toma(base, archivo)
                return self._json({"error": error}, 400) if error else self._json({"ok": True, "descanso": descanso()})
            if u.path == "/api/quitar_toma":
                COLA.pop(k, None)
                if base is not None:
                    try:
                        (base / "otra_toma.json").unlink()
                    except OSError:
                        pass
                return self._json({"ok": True})
            if u.path == "/api/renombrar":
                nombre = " ".join(str(cuerpo.get("nombre", "")).split())[:80]
                lista = anotados()
                for t in lista:
                    if comun.clave(t["carpeta"]) == k:
                        t.pop("nombre", None)
                        if nombre:
                            t["nombre"] = nombre
                guardar_trabajos(lista)
                _res.pop(k, None)
                return self._json({"ok": True})
            if u.path == "/api/ocultar":  # saca el trabajo de la lista; la carpeta y sus archivos no se tocan
                guardar_trabajos([t for t in anotados() if comun.clave(t["carpeta"]) != k])
                return self._json({"ok": True})
            if u.path == "/api/tomar":
                r = tomar_descarga(base, cuerpo.get("nombre", ""), cuerpo.get("id", ""),
                                   ARCHIVOS.get(str(cuerpo.get("archivo", "tarjetas")), "tarjetas.json"))
                return self._json(r, 400 if "error" in r else 200)
            if u.path == "/api/quitar_traida":
                r = quitar_traida(base, str(cuerpo.get("ruta", "")))
                return self._json(r, 400 if "error" in r else 200)
            if u.path == "/api/carpeta_descargas":
                if "mover" in cuerpo:
                    comun.cambiar_modo(bool(cuerpo["mover"]), "descargas_mover")
                    return self._json({"ok": True, "mover": bool(cuerpo["mover"])})
                ruta = str(cuerpo.get("ruta", "")).strip().strip('"')
                if ruta and not os.path.isdir(ruta):
                    return self._json({"error": "Esa carpeta no existe en esta computadora."}, 400)
                comun.cambiar_modo(ruta, "descargas")
                return self._json({"ok": True, "carpeta": str(carpeta_descargas())})
            if u.path == "/api/modo":
                return self._json(cambiar_modo(base, str(cuerpo.get("modo", ""))))
            if u.path == "/api/prompt_marca":
                arch = ARCHIVOS.get(str(cuerpo.get("archivo", "prompts")), "prompts.json")
                return self._json(dict(marcar_prompt(base, cuerpo.get("id", ""), cuerpo.get("copiado"), cuerpo.get("hecho"), arch), ok=True))
            if u.path == "/api/mostrar":
                rel = str(cuerpo.get("archivo", ""))
                destino = (self._dentro(base, rel) or self._dentro(base, rel, carpeta=True)) if rel else base
                mostrar_en_carpeta(destino or base)
                return self._json({"ok": True})
            return self._json({"error": "no existe"}, 404)
        except Exception as e:  # noqa: BLE001
            return self._json({"error": str(e)[:200]}, 500)


def servir(puerto):
    global SRV
    for p in range(puerto, puerto + 6):
        try:
            SRV = http.server.ThreadingHTTPServer(("127.0.0.1", p), Tablero)
        except OSError:
            if comun.tablero_vivo(p):
                print("centro de control: ya estaba abierta en http://localhost:%d" % p, flush=True)
                return 0
            continue
        SRV.daemon_threads = True
        if p != puerto:  # el puerto de siempre estaba ocupado por otra cosa: se anota el nuevo
            c = comun.leer_json(comun.LOCAL / "config.json")
            c["puerto"] = p
            comun.guardar_json(comun.LOCAL / "config.json", c)
        threading.Thread(target=despachar, daemon=True).start()
        threading.Thread(target=comun.limpiar_cache, daemon=True).start()
        print("centro de control: http://localhost:%d" % p, flush=True)
        try:
            SRV.serve_forever()
        except KeyboardInterrupt:
            pass
        return 0
    print("centro de control: no hay un puerto libre entre %d y %d" % (puerto, puerto + 5), flush=True)
    return 1


def reiniciar(puerto):
    """Si hay un centro de control abierto, lo cierra y abre el de la versión que está en el disco."""
    import urllib.request

    if not comun.tablero_vivo(puerto):
        return 0  # no estaba abierta: se abre sola con la próxima tanda
    try:
        urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:%d/api/salir" % puerto, data=b"{}", method="POST"), timeout=3).read()
    except Exception:  # noqa: BLE001
        pass
    for _ in range(30):
        if not comun.tablero_vivo(puerto):
            break
        time.sleep(0.1)
    if comun.tablero_vivo(puerto):
        print("centro de control: sigue abierta la versión anterior (se cambia sola con la próxima tanda)", flush=True)
        return 0
    comun.suelto([comun.python_skill(), str(AQUI / "tablero.py"), "--servir", str(puerto)])
    print("centro de control: reiniciada con la versión %s" % comun.version(), flush=True)
    return 0


if __name__ == "__main__":
    if "--reiniciar" in sys.argv[1:]:
        sys.exit(reiniciar(int(comun.config()["puerto"])))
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
        direccion = comun.asegurar_tablero(args[0])
        print("trabajo: %s" % direccion, flush=True)
        cuantos, avisos = revisar_prompts(Path(args[0]))
        if cuantos is not None:
            print("prompts para copiar: %d · %s&vista=prompts" % (cuantos, direccion), flush=True)
            for a in avisos:
                print("  ARREGLAR en prompts.json: %s" % a, flush=True)
        sys.exit(2 if avisos else 0)
    sys.exit(servir(puerto))
