# -*- coding: utf-8 -*-
"""Motor Higgsfield: la parte local de generar las imágenes por el MCP de Higgsfield.

Claude genera con las herramientas del MCP (media_upload, generate_image_batch, jobs_wait); este script hace lo de
la computadora: saber qué referencias faltan subir, armar los pedidos listos para mandar, subir los bytes, bajar
las imágenes a la carpeta del trabajo y avisarle al centro de control. Ver recetas/higgsfield.md.

  <py> higgsfield.py plan  <tanda.json> [IDS...]           pedidos listos (o qué referencias subir antes)
  <py> higgsfield.py subir <tanda.json> <ref> <media_id> <upload_url>   sube el archivo y anota su media_id
  <py> higgsfield.py bajar <tanda.json> <ID>=<url> [...]   baja cada resultado como <ID>_<n>.jpg
  <py> higgsfield.py fallo <tanda.json> <ID> "<motivo>"    anota que ese pedido falló (rechazo, nsfw...)
  <py> higgsfield.py fin   <tanda.json>                    cierra la tanda en el centro de control
"""
import json, mimetypes, sys, time, urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun  # noqa: E402

# Qué modelo usa cada prompt si la tanda no dice "motor". Medido el 12-12: Soul 0,12 créditos (1 sola referencia,
# el mejor look UGC de personas); Nano Banana 2 a 1k 1,5 créditos (hasta 14 referencias: creadora + producto).
MOTORES = {
    "soul":  {"model": "soul_2", "quality": "1.5k", "max_refs": 1, "rol": "image"},
    "nano2": {"model": "nano_banana_2", "resolution": "1k", "max_refs": 14, "rol": "image_references"},
    "nano":  {"model": "nano_banana", "max_refs": 8, "rol": "image_references"},
    "pro":   {"model": "nano_banana_pro", "resolution": "1k", "max_refs": 14, "rol": "image_references"},
}


def cargar(tanda):
    tanda = Path(tanda).resolve()
    cfg = json.loads(tanda.read_text(encoding="utf-8"))
    return tanda, tanda.parent, cfg


def refs_de(cfg, p):
    return list(p.get("refs", cfg.get("refs", [])))


def motor_de(cfg, p):
    m = p.get("motor") or cfg.get("motor")
    if m:
        return m
    # Probado el 12-12: Soul toma la referencia como ESTILO, no como identidad (con la foto madre salió otra mujer).
    # 21-12 Jeis: Soul es SOLO para la POLA MADRE (la creadora nueva, sin referencias). Todo lo demás, Nano Banana 2.
    return "soul" if (not refs_de(cfg, p) and texto_de(p).lstrip().upper().startswith("POLA MADRE")) else "nano2"


def texto_de(p):
    if "text" in p:
        return p["text"]
    j = p.get("json", {})
    return "\n".join("%s: %s" % (k.upper().replace("_", " "), v) for k, v in j.items())


def ids_subidos(base):
    return comun.leer_json(base / "hf_refs.json", {})


def estado_inicial(base, cfg, prompts):
    ruta = base / "estado.json"
    viejo = comun.leer_json(ruta, {})
    previos = {x["id"]: x for x in viejo.get("prompts", [])}
    count = int(cfg.get("count", 1))
    d = {"tanda": "tanda.json", "titulo": cfg.get("titulo", ""), "perfil": "Higgsfield", "proyecto": None,
         "carpeta": cfg.get("out", "sb"), "count": count, "inicio": time.time(), "fin": None, "fase": "pegando",
         "mensaje": "Generando en Higgsfield…", "version": comun.version(), "motor": "higgsfield", "prompts": []}
    for x in viejo.get("prompts", []):
        if x["id"] not in {p["id"] for p in prompts}:
            d["prompts"].append(x)
    for p in prompts:
        v = previos.get(p["id"], {})
        d["prompts"].append({"id": p["id"], "plano": p.get("plano"), "estado": "pegado", "pedidas": count,
                             "llegaron": 0, "archivos": v.get("archivos", []), "motivo": ""})
    comun.guardar_json(ruta, d)
    return d


def cmd_plan(tanda, solo):
    tanda, base, cfg = cargar(tanda)
    prompts = [p for p in cfg["prompts"] if not solo or p["id"] in solo]
    subidos = ids_subidos(base)
    faltan = sorted({r for p in prompts for r in refs_de(cfg, p) if r not in subidos})
    for r in faltan:
        if not (base / r).is_file():
            print("TANDA MAL ESCRITA: no existe la referencia %s" % r); return 5
    if faltan:
        print(json.dumps({"subir_primero": [{"ref": r, "filename": Path(r).name,
                          "content_type": mimetypes.guess_type(r)[0] or "image/jpeg"} for r in faltan]}, ensure_ascii=False))
        print("SUBIR: pedir media_upload con esos archivos, después «higgsfield.py subir» por cada uno, media_confirm, y volver a correr plan.")
        return 0
    count = int(cfg.get("count", 1))
    pedidos, indice = [], {}
    for i, p in enumerate(prompts):
        m = MOTORES[motor_de(cfg, p)]
        refs = refs_de(cfg, p)
        if len(refs) > m["max_refs"]:
            print("TANDA MAL ESCRITA: %s lleva %d referencias y %s acepta %d (usá motor nano2)" % (p["id"], len(refs), m["model"], m["max_refs"])); return 5
        params = {"model": m["model"], "aspect_ratio": cfg.get("aspecto", "9:16"), "use_unlim": False, "prompt": texto_de(p)}
        for k in ("quality", "resolution"):
            if k in m:
                params[k] = m[k]
        if refs:
            params["medias"] = [{"value": subidos[r], "role": m["rol"]} for r in refs]
        for v in range(count):
            n = i * 10 + v
            pedidos.append({"index": n, "params": params}); indice[str(n)] = p["id"]
    comun.guardar_json(base / "hf_pedidos.json", {"indice": indice, "creado": time.time()})
    estado_inicial(base, cfg, prompts)
    url = comun.asegurar_tablero(base, cfg.get("titulo", ""))
    print("centro de control: %s" % url)
    for k in range(0, len(pedidos), 12):  # generate_image_batch acepta hasta 12 por llamada
        print("LOTE %d: %s" % (k // 12 + 1, json.dumps(pedidos[k:k + 12], ensure_ascii=False)))
    print("LISTO PARA MANDAR: %d imágenes en %d lote(s). Índice → id en hf_pedidos.json." % (len(pedidos), (len(pedidos) + 11) // 12))
    return 0


def cmd_subir(tanda, ref, media_id, url):
    tanda, base, cfg = cargar(tanda)
    f = base / ref
    tipo = mimetypes.guess_type(str(f))[0] or "image/jpeg"
    req = urllib.request.Request(url, data=f.read_bytes(), method="PUT",
                                 headers={"Content-Type": tipo, "If-None-Match": "*"})
    with urllib.request.urlopen(req, timeout=120) as r:
        if r.status != 200:
            print("FALLÓ la subida (%s)" % r.status); return 1
    d = ids_subidos(base); d[ref] = media_id
    comun.guardar_json(base / "hf_refs.json", d)
    print("subida %s → %s (falta media_confirm)" % (ref, media_id))
    return 0


def cmd_bajar(tanda, pares):
    tanda, base, cfg = cargar(tanda)
    est = comun.leer_json(base / "estado.json", {})
    por_id = {x["id"]: x for x in est.get("prompts", [])}
    out_rel = cfg.get("out", "sb"); out = base / out_rel; out.mkdir(parents=True, exist_ok=True)
    indice = comun.leer_json(base / "hf_pedidos.json", {}).get("indice", {})
    try:
        from PIL import Image
    except ImportError:
        Image = None
    for par in pares:
        clave, url = par.split("=", 1)
        pid = indice.get(clave, clave)  # se acepta el índice del lote o el id
        n = 1
        while any((out / ("%s_%d%s" % (pid, n, e))).exists() for e in (".jpg", ".png")):
            n += 1
        dst = out / ("%s_%d.jpg" % (pid, n))
        tmp = dst.with_name(dst.name + ".part")
        with urllib.request.urlopen(url, timeout=120) as r:
            tmp.write_bytes(r.read())
        if Image:
            Image.open(tmp).convert("RGB").save(dst, "JPEG", quality=92); tmp.unlink()
        else:
            tmp.replace(dst.with_suffix(".png")); dst = dst.with_suffix(".png")
        x = por_id.get(pid)
        if x:
            x["llegaron"] += 1; x["archivos"].append("%s/%s" % (out_rel, dst.name))
            x["estado"] = "listo" if x["llegaron"] >= x["pedidas"] else "llegando"
        print("llegó %s → %s" % (pid, dst.name))
    est["actualizado"] = time.time()
    if por_id and all(x["estado"] in ("listo", "falló") for x in por_id.values()):
        est.update(fin=time.time(), fase="listo", mensaje="Listo")
    comun.guardar_json(base / "estado.json", est)
    comun.registrar_trabajo(base, cfg.get("titulo", ""))
    return 0


def cmd_fallo(tanda, pid, motivo):
    tanda, base, cfg = cargar(tanda)
    est = comun.leer_json(base / "estado.json", {})
    pid = comun.leer_json(base / "hf_pedidos.json", {}).get("indice", {}).get(pid, pid)
    for x in est.get("prompts", []):
        if x["id"] == pid:
            x.update(estado="falló", motivo=motivo)
    comun.guardar_json(base / "estado.json", est)
    print("anotado: %s falló (%s)" % (pid, motivo))
    return 0


def cmd_fin(tanda):
    tanda, base, cfg = cargar(tanda)
    est = comun.leer_json(base / "estado.json", {})
    faltan = [x["id"] for x in est.get("prompts", []) if x.get("llegaron", 0) == 0]
    est.update(fin=time.time(), fase="listo" if not faltan else "faltan",
               mensaje="Listo" if not faltan else "Faltan: " + " ".join(faltan))
    comun.guardar_json(base / "estado.json", est)
    print("LISTO" if not faltan else "FALTAN %s" % " ".join(faltan))
    return 0 if not faltan else 1


def main(a):
    if len(a) < 2:
        print(__doc__); return 5
    c, t = a[0], a[1]
    if c == "plan": return cmd_plan(t, set(a[2:]))
    if c == "subir": return cmd_subir(t, a[2], a[3], a[4])
    if c == "bajar": return cmd_bajar(t, a[2:])
    if c == "fallo": return cmd_fallo(t, a[2], a[3] if len(a) > 3 else "")
    if c == "fin": return cmd_fin(t)
    print(__doc__); return 5


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
