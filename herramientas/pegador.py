# -*- coding: utf-8 -*-
"""Pegador de IMÁGENES de Flow: un navegador (fuera de pantalla), un proyecto, una cuenta. Los prompts se pegan
SEGUIDOS, sin esperar el resultado de cada uno, como una persona copiando y pegando. Cada imagen se baja apenas
llega con el id de su prompt (P1A_1.jpg, P1A_2.jpg...) y nunca pisa una que ya estaba.

  <python de la skill> pegador.py tanda.json [P1A P3B ...] [--perfil X] [--validar] [--sin-tablero]
      ids al final = generar solo esos prompts     --validar = revisar la tanda sin abrir Flow

tanda.json = {"titulo": "Nyxelia G3", "out": "sb", "count": 2, "aspecto": "9:16",
              "refs": ["creadora.jpg", "frasco.jpg"],                refs por defecto de cada prompt
              "prompts": [{"id": "P1A", "plano": 1, "refs": [...],   (opcional: REEMPLAZA las de arriba; [] = sin refs)
                           "json": {...}  |  "text": "..."}]}

Perfiles de Flow: el de local/config.json ("perfil") y, si hay, los de repuesto ("perfiles": ["trabajo", "trabajo2"]).
Si Flow marca un perfil por «actividad inusual», el pegador corta ahí, sigue SOLO con el siguiente perfil y deja
descansar al marcado 20 minutos. Con --perfil X se usa solo ese.

Qué deja: las imágenes en <out>/, log.txt y estado.json (lo lee el tablero en vivo).
Cómo termina (código de salida):
  0 todo llegó · 1 faltaron algunas (dice cuáles) · 2 sin sesión de Flow · 3 Flow marcó la cuenta (cortó al instante)
  4 el perfil está en uso por otro pegador · 5 la tanda está mal escrita · 6 falta instalar"""
import asyncio, json, os, random, re, sys, time, urllib.parse, urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun  # noqa: E402

T0 = time.time()
ASPECTOS = {"9:16": "PORTRAIT", "16:9": "LANDSCAPE", "1:1": "SQUARE", "4:3": "LANDSCAPE_FOUR_THREE", "3:4": "PORTRAIT_THREE_FOUR"}
ESPERA_SIN_NOVEDAD = 120  # segundos sin que llegue nada: se deja de esperar
LOGF = None


class _Marcada(Exception):
    """Flow marcó la cuenta: no se manda nada más con este perfil."""


def log(msg):
    s = "%s +%5.1fs %s" % (time.strftime("%H:%M:%S"), time.time() - T0, msg)
    print(s, flush=True)
    if LOGF:
        with open(LOGF, "a", encoding="utf-8") as f:
            f.write(s + "\n")


def texto(p):
    return p["text"] if "text" in p else json.dumps(p["json"], ensure_ascii=False)


def plano(s):
    """Texto reducido a letras y números, para reconocer qué prompt viaja en cada pedido."""
    s = re.sub(r"\\+u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), s)
    return re.sub(r"[^0-9a-záéíóúñü]", "", s.lower())


def firmas(prompts):
    """Por cada prompt, un pedazo de su texto que SOLO tiene él. Si dos prompts son iguales se les agrega una marca."""
    for _ in range(2):
        planos = {p["id"]: plano(texto(p)) for p in prompts}
        firma, repetidos = {}, []
        for i, t in planos.items():
            otros = [o for j, o in planos.items() if j != i]
            # las ventanas cubren también el final del texto: ahí va la marca «toma <id>» de los prompts iguales
            inicios = list(range(0, max(1, len(t) - 50), 10)) + [max(0, len(t) - 50)]
            firma[i] = next((t[k:k + 50] for k in inicios
                             if not any(t[k:k + 50] in o for o in otros)), None)
            if firma[i] is None:
                repetidos.append(i)
        if not repetidos:
            return firma
        for p in prompts:  # prompts idénticos: una marca para poder nombrar cada imagen con su id
            if p["id"] in repetidos:
                if "json" in p and isinstance(p["json"], dict):
                    p["json"] = dict(p["json"], toma="toma %s" % p["id"])
                else:
                    p["text"] = "%s\n(toma %s)" % (texto(p), p["id"])
    return {i: (f or planos[i][:50]) for i, f in firma.items()}


def validar(cfg, base, solo):
    """Problemas de la tanda que se pueden ver sin abrir Flow."""
    mal = []
    if not isinstance(cfg.get("prompts"), list) or not cfg["prompts"]:
        return ["la tanda no tiene «prompts»"], []
    ids = [str(p.get("id", "")) for p in cfg["prompts"]]
    for i in sorted({i for i in ids if ids.count(i) > 1}):
        mal.append("id repetido: %s" % i)
    for p in cfg["prompts"]:
        i = str(p.get("id", ""))
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._\-]*", i):
            mal.append("id inválido «%s»: solo letras, números, punto y guiones (sin espacios)" % i)
        if "text" not in p and "json" not in p:
            mal.append("%s: no tiene «json» ni «text»" % i)
    if cfg.get("aspecto", "9:16") not in ASPECTOS:
        mal.append("aspecto «%s» no existe: usar %s" % (cfg.get("aspecto"), ", ".join(ASPECTOS)))
    try:
        if not 1 <= int(cfg.get("count", 1)) <= 4:
            mal.append("count va de 1 a 4")
    except (TypeError, ValueError):
        mal.append("count tiene que ser un número de 1 a 4")
    for i in solo:
        if i not in ids:
            mal.append("no hay ningún prompt con id %s" % i)
    prompts = [p for p in cfg["prompts"] if not solo or p["id"] in solo]
    defecto = cfg.get("refs", [])
    for p in prompts:
        for r in p.get("refs", defecto):
            if not (base / r).is_file():
                mal.append("%s: no existe la referencia %s" % (p.get("id"), r))
    return sorted(set(mal)), prompts


def orden_de_perfiles(cfg, cli):
    """A qué perfiles se les pide y en qué orden. Devuelve (perfiles, los que descansan por marca reciente)."""
    if cli:
        return [cli], []
    base = []
    for p in [cfg.get("profile")] + comun.perfiles():
        if p and p not in base:
            base.append(p)
    r, ahora = comun.ritmo(), time.time()
    descansan = comun.descanso(base)
    libres = [p for p in base if p not in [d[0] for d in descansan]]
    if not cfg.get("profile"):  # sin perfil fijo en la tanda: primero el que menos pidió en el último cuarto de hora
        libres.sort(key=lambda p: sum(n for t, n in r.get(p, {}).get("envios", []) if ahora - t < 900))
    return libres, descansan


class Estado:
    """estado.json: lo que el tablero muestra en vivo (qué se pegó, qué llegó, qué falta)."""

    def __init__(self, base, tanda, cfg, prompts, out_rel, count, perfil):
        self.ruta = base / "estado.json"
        self.d = {"tanda": tanda, "titulo": cfg.get("titulo", ""), "perfil": perfil, "proyecto": cfg.get("project"),
                  "carpeta": out_rel, "count": count, "inicio": time.time(), "fin": None, "fase": "abriendo",
                  "mensaje": "Abriendo Flow…", "version": comun.version(),
                  "prompts": [{"id": p["id"], "plano": p.get("plano"), "estado": "cola", "pedidas": count,
                               "llegaron": 0, "archivos": [], "motivo": ""} for p in prompts]}
        self.por_id = {x["id"]: x for x in self.d["prompts"]}
        self.guardar()

    def guardar(self):
        self.d["actualizado"] = time.time()
        try:
            comun.guardar_json(self.ruta, self.d)
        except OSError:
            pass

    def fase(self, fase, mensaje=""):
        self.d.update(fase=fase, mensaje=mensaje)
        self.guardar()

    def prompt(self, i, **kw):
        self.por_id[i].update(kw)
        self.guardar()


def _bajar(url, dst):
    tmp = dst.with_name(dst.name + ".part")
    with urllib.request.urlopen(url, timeout=60) as r, open(tmp, "wb") as f:
        while True:
            b = r.read(1 << 16)
            if not b:
                break
            f.write(b)
    if tmp.stat().st_size < 2000:
        raise OSError("archivo vacío")
    os.replace(tmp, dst)  # el tablero nunca ve una imagen a medio bajar


async def correr(cfg_path, solo, perfil_cli, con_tablero):
    global LOGF
    cfg_path = Path(cfg_path).resolve()
    base = cfg_path.parent
    try:
        cfg = json.load(open(cfg_path, encoding="utf-8"))
    except (OSError, ValueError) as e:
        print("TANDA MAL ESCRITA: %s" % e)
        return 5
    mal, prompts = validar(cfg, base, solo)
    if mal:
        print("TANDA MAL ESCRITA:\n  - " + "\n  - ".join(mal))
        return 5
    out_rel = cfg.get("out", "sb")
    out = (base / out_rel).resolve()
    out.mkdir(parents=True, exist_ok=True)
    LOGF = base / cfg.get("log", "log.txt")
    count = int(cfg.get("count", 1))
    perfiles, descansan = orden_de_perfiles(cfg, perfil_cli)
    defecto = [str(r) for r in cfg.get("refs", [])]
    refs_de = {p["id"]: tuple((base / r).resolve() for r in p.get("refs", defecto)) for p in prompts}
    firma = firmas(prompts)
    est = Estado(base, cfg_path.name, cfg, prompts, out_rel, count, perfiles[0] if perfiles else "")
    if con_tablero:
        try:
            log("previsualización: %s" % comun.asegurar_tablero(base, cfg.get("titulo", "")))
        except Exception as e:  # noqa: BLE001
            log("la previsualización no abrió (%s): se sigue igual" % str(e)[:80])

    def terminar(codigo, fase, mensaje):
        est.d["fin"] = time.time()
        est.fase(fase, mensaje)
        log(mensaje)
        return codigo

    if not perfiles:  # todos los perfiles fueron marcados hace poco: insistir empeora la marca
        cuando = time.strftime("%H:%M", time.localtime(min(t for _, t in descansan)))
        return terminar(3, "marcada", "CUENTA MARCADA hace poco (%s): no se manda nada para no empeorarlo. Probar de nuevo a las %s, "
                        "o sumar un perfil de repuesto (INSTALAR.md). Para insistir igual: --perfil %s"
                        % (", ".join(p for p, _ in descansan), cuando, descansan[0][0]))
    log("PEGADOR %s: %d prompts x %d · perfil %s%s" % (comun.version(), len(prompts), count, perfiles[0],
                                                      " (repuesto: %s)" % ", ".join(perfiles[1:]) if perfiles[1:] else ""))

    try:
        from gflow_cli._cli_helpers import _make_provider_dir, _resolve_profile
        from gflow_cli.api.client import FlowApiClient
        from gflow_cli.api.image import Aspect, GenerateImageRequest
        from gflow_cli.api.transports._mc_common import (_OPTION_TITLES_JS, COMPOSER, IMAGE_SUBMIT_RPC, PICKER_OPTION, url_rpcid)
        from gflow_cli.api.transports.batchexecute import image_records, parse_frames
        from gflow_cli.api.transports.migrated_composer import MigratedComposer
        from gflow_cli.config import get_settings
        from gflow_cli import errors as E
    except ImportError as e:
        return terminar(6, "error", "FALTA INSTALAR (%s): correr el instalador de la skill" % e)

    proyectos = cfg.setdefault("proyectos", {})
    if cfg.get("project") and not proyectos:  # tandas anteriores: un solo proyecto, el del perfil de la tanda
        proyectos[cfg.get("profile") or comun.config()["perfil"]] = cfg["project"]

    def guardar_tanda():
        guardada = comun.leer_json(cfg_path)  # se conserva el texto original de los prompts
        guardada["proyectos"], guardada["project"] = proyectos, cfg.get("project")
        comun.guardar_json(cfg_path, guardada)

    siguiente = {}

    def numero(i):
        """El próximo número libre para ese id: una imagen nueva nunca pisa una anterior."""
        if i not in siguiente:
            usados = [int(m.group(1)) for d in (out, base / "aprobadas", base / "_descarte") if d.is_dir()
                      for f in d.glob("%s_*.jpg" % i) if (m := re.fullmatch(r"%s_(\d+)(-\d+)?" % re.escape(i), f.stem))]
            siguiente[i] = max(usados, default=0)
        siguiente[i] += 1
        return siguiente[i]

    anunciadas = {}   # id -> imágenes que Flow ya respondió (se están bajando)
    primera = {}      # id -> cuándo llegó su primera respuesta
    rechazados = {}   # id -> motivo (Flow rechazó el contenido: no se reintenta)
    marcada = []      # Flow marcó el perfil en uso: no se le manda nada más
    por_marca = set() # ids que Flow rechazó por la marca: van al perfil siguiente
    novedad = [time.time()]
    bajadas = []

    async def bajar(i, url):
        n = numero(i)
        dst = out / ("%s_%d.jpg" % (i, n))
        loop = asyncio.get_running_loop()
        for intento in range(4):
            try:
                await loop.run_in_executor(None, _bajar, url, dst)
                p = est.por_id.get(i)
                if p is not None:
                    p["llegaron"] += 1
                    p["archivos"].append("%s/%s" % (out_rel, dst.name))
                    p["estado"] = "listo" if p["llegaron"] >= p["pedidas"] else "llegando"
                    p["motivo"] = ""
                    est.guardar()
                return
            except Exception as e:  # noqa: BLE001
                if intento == 3:
                    log("NO BAJÓ %s: %s" % (dst.name, str(e)[:120]))
                await asyncio.sleep(1.5 * (intento + 1))

    async def sesion(perfil, pendientes):
        """Una sesión de Flow con un perfil. Devuelve "ok", "marcada" o (código, fase, mensaje) si ese perfil no sirve."""
        marcada.clear()
        por_marca.clear()
        est.d["perfil"] = perfil
        try:
            pdir = _make_provider_dir(_resolve_profile(perfil))
        except SystemExit:
            return (2, "sin_sesion", "SIN SESIÓN: el perfil «%s» nunca entró a Flow. La persona corre:  gflow auth login --profile %s" % (perfil, perfil))
        try:
            async with FlowApiClient(profile_dir=pdir, headless=get_settings().headless, transport=None, out_dir=out) as client:
                P = {"pid": proyectos.get(perfil)}

                async def proyecto_nuevo():
                    P["pid"] = (await client.create_project(title=cfg.get("titulo") or "storyboard %s" % time.strftime("%d-%m %H:%M"))).project_id
                    proyectos[perfil] = cfg["project"] = P["pid"]  # se guarda: las repeticiones reusan proyecto y subidas
                    guardar_tanda()

                guardado = bool(P["pid"])
                if not guardado:
                    await proyecto_nuevo()
                page = client.transport._page

                async def on_response(response):
                    try:
                        if url_rpcid(str(response.url)) != IMAGE_SUBMIT_RPC:
                            return
                        cuerpo = plano(urllib.parse.unquote_plus(response.request.post_data or ""))
                        quien = next((i for i, f in firma.items() if f and f in cuerpo), None)
                        try:
                            txt = await response.text()
                        except Exception:  # noqa: BLE001 - Chrome a veces pierde el cuerpo: la imagen se pide de nuevo
                            log("respuesta perdida de %s: se repite al final" % (quien or "?"))
                            return
                        motivos = re.findall(r"PUBLIC_ERROR_[A-Z_]+", txt)
                        if response.status != 200 or motivos:
                            motivo = motivos[0] if motivos else "HTTP %s" % response.status
                            if "UNUSUAL_ACTIVITY" in motivo:
                                if not marcada:
                                    log("Flow MARCÓ el perfil «%s» (%s): no se le manda nada más" % (perfil, motivo))
                                    comun.ritmo_anotar(perfil, marcada=True)
                                marcada.append(time.time())
                                if quien:
                                    por_marca.add(quien)
                                    est.prompt(quien, estado="cola", motivo=motivo)
                            else:
                                log("Flow RECHAZÓ %s: %s" % (quien or "?", motivo))
                                if quien:
                                    rechazados[quien] = motivo
                                    est.prompt(quien, estado="falló", motivo=motivo)
                            return
                        n = 0
                        for rpcid, payload in parse_frames(txt):
                            if rpcid != IMAGE_SUBMIT_RPC:
                                continue
                            for r in image_records(rpcid, payload):
                                if getattr(r, "image_url", None):
                                    n += 1
                                    bajadas.append(asyncio.ensure_future(bajar(quien or "img", r.image_url)))
                        novedad[0] = time.time()
                        if quien and n:
                            anunciadas[quien] = anunciadas.get(quien, 0) + n
                            primera.setdefault(quien, time.time())
                        log("llegó %s (%d)" % (quien or "img", n))
                    except Exception as e:  # noqa: BLE001
                        log("respuesta ilegible: %s" % str(e)[:160])

                page.on("response", on_response)
                comp = MigratedComposer()

                async def limpiar(_page=None):
                    """Vacía el cuadro del prompt. gflow usa «Control+a», que en Mac no selecciona todo."""
                    await page.locator(COMPOSER).first.click(timeout=5000)
                    await page.keyboard.press("ControlOrMeta+a")
                    await page.keyboard.press("Backspace")
                    await page.wait_for_timeout(500)

                comp.clear_composer = limpiar  # también lo usan por dentro los caminos lentos de gflow
                pedido = GenerateImageRequest(prompt=texto(prompts[0]), count=count, ref_paths=(),
                                              aspect=getattr(Aspect, ASPECTOS[cfg.get("aspecto", "9:16")]))

                async def abrir_editor():
                    await comp.ensure_editor_for(page, P["pid"], needs_classic=True)
                    for _ in range(3):  # cartel de Flow tapando el editor: se anota y se cierra
                        ov = page.locator("div.cdk-overlay-pane")
                        if not await ov.count():
                            break
                        try:
                            cartel = " ".join((await ov.first.inner_text(timeout=2000)).split())[:300]
                        except Exception:  # noqa: BLE001
                            cartel = "?"
                        log("CARTEL de Flow: %s" % cartel)
                        await page.keyboard.press("Escape")
                        await page.wait_for_timeout(800)
                    await comp.apply_image_settings(page, pedido)

                try:
                    await abrir_editor()
                except (E.AuthExpiredError, E.AuthMissingError, E.FlowAccountChooserError, E.FlowAccessUnavailableError):
                    raise
                except Exception as e:  # noqa: BLE001
                    if not guardado:
                        raise
                    log("el proyecto guardado no abrió con «%s» (%s): se crea uno nuevo" % (perfil, type(e).__name__))
                    await proyecto_nuevo()
                    await abrir_editor()
                est.d["proyecto"] = P["pid"]
                log("proyecto %s · perfil %s" % (P["pid"], perfil))

                # --- referencias: cada archivo se sube UNA vez por proyecto (queda anotado para las repeticiones)
                cache_ruta = base / ".flow_subidas.json"
                cache = comun.leer_json(cache_ruta)
                subidas = {}

                def huella(r):
                    s = r.stat()
                    return "%s|%s|%d|%d" % (P["pid"], r, s.st_size, int(s.st_mtime))

                todas = sorted({r for p in pendientes for r in refs_de[p["id"]]})
                nuevas = [r for r in todas if huella(r) not in cache]
                if nuevas:
                    est.fase("subiendo", "Subiendo %d referencias…" % len(nuevas))
                for r in todas:
                    if huella(r) in cache:
                        subidas[r] = tuple(cache[huella(r)])
                        continue
                    try:
                        t = time.time()
                        subidas[r] = tuple(await comp.upload(page, P["pid"], r))
                        cache[huella(r)] = list(subidas[r])
                        comun.guardar_json(cache_ruta, cache)
                        log("subida %s (%.1fs)" % (r.name, time.time() - t))
                    except Exception as e:  # noqa: BLE001
                        log("no subió %s: %s" % (r.name, str(e)[:160]))
                log("editor listo · %d referencias (%d ya estaban subidas)" % (len(todas), len(todas) - len(nuevas)))

                async def mencionar(nombre, esperados):
                    """Menciona una referencia ya subida por su nombre único. No aprieta Enter hasta ver que la
                    primera opción del buscador es EXACTAMENTE esa (nunca cuelga otra imagen por apuro)."""
                    antes = await comp._caret_to_end(page)
                    await page.keyboard.type("@", delay=40)
                    for _ in range(20):  # el buscador tarda en abrir
                        if await page.locator(PICKER_OPTION).count():
                            break
                        await page.wait_for_timeout(120)
                    await page.keyboard.type(nombre, delay=18)
                    firme, titulos = 0, []
                    fin = time.monotonic() + 7
                    while time.monotonic() < fin:
                        titulos = [str(x).strip() for x in await page.evaluate(_OPTION_TITLES_JS, PICKER_OPTION)]
                        firme = firme + 1 if titulos and titulos[0] == nombre else 0
                        if firme >= 2:
                            break
                        await page.wait_for_timeout(130)
                    if firme < 2:
                        await page.keyboard.press("Escape")
                        await page.wait_for_timeout(400)
                        raise RuntimeError("el buscador no ofreció %s (ofreció %s)" % (nombre, titulos[:3] or "nada"))
                    await page.keyboard.press("Enter")
                    chips = []
                    for _ in range(25):
                        chips = await comp.read_chips(page)
                        if len(chips) == esperados:
                            break
                        await page.wait_for_timeout(120)
                    if len(chips) != esperados or len(chips) != len(antes) + 1:
                        raise RuntimeError("la referencia %s no quedó puesta (%d de %d)" % (nombre, len(chips), esperados))
                    await page.keyboard.type(" ", delay=30)

                async def poner_refs(p, mis):
                    await comp.clear_composer(page)
                    if not mis:
                        return
                    try:
                        for n, r in enumerate(mis, start=1):
                            if r not in subidas:
                                raise RuntimeError("%s no está subida" % r.name)
                            await mencionar(subidas[r][1], n)
                        return
                    except Exception as e:  # noqa: BLE001
                        log("mención rápida de %s falló (%s): camino lento" % (p["id"], str(e)[:110]))
                    try:  # camino lento de gflow (esperas fijas)
                        await comp.clear_composer(page)
                        for n, r in enumerate(mis, start=1):
                            await comp._mention_by_name(page, subidas[r][1], expect_chips=n)
                        return
                    except Exception as e:  # noqa: BLE001
                        log("no reusó las refs de %s (%s): se suben de nuevo" % (p["id"], str(e)[:90]))
                    await comp.clear_composer(page)
                    ids = await comp.attach_references(page, P["pid"], mis)  # sube y menciona
                    log("refs de %s subidas de nuevo (%d)" % (p["id"], len(ids)))

                async def pegar(p):
                    t = time.time()
                    mis = refs_de[p["id"]]
                    await poner_refs(p, mis)
                    await comp.send_prompt(page, texto(p), append=bool(mis))
                    submit = await comp._pre_submit_gate(page)
                    for _ in range(60):
                        if await submit.is_enabled():
                            break
                        await asyncio.sleep(0.25)
                    if marcada:  # la marca llegó mientras se armaba este prompt: no se manda
                        raise _Marcada()
                    await submit.click()
                    novedad[0] = time.time()
                    comun.ritmo_anotar(perfil, imagenes=count)
                    est.prompt(p["id"], estado="pegado", motivo="")
                    log("pegado %s (%.1fs)" % (p["id"], time.time() - t))

                async def esperar(ids):
                    def faltan():
                        # falta si Flow todavía no respondió; si respondió con menos de las pedidas, 8 s más de gracia
                        return [i for i in ids if i not in rechazados and i not in por_marca and (
                            anunciadas.get(i, 0) == 0 or (anunciadas[i] < count and time.time() - primera[i] < 8))]
                    tope = time.time() + 300
                    while faltan() and time.time() < tope and time.time() - novedad[0] < ESPERA_SIN_NOVEDAD:
                        if marcada and time.time() - marcada[0] > 75:
                            break
                        await asyncio.sleep(1)
                        if int(time.time()) % 5 == 0:
                            est.guardar()  # latido: el tablero sabe que sigue vivo
                    if bajadas:
                        await asyncio.gather(*bajadas, return_exceptions=True)

                def sin_imagen(lista):
                    return [p for p in lista if est.por_id[p["id"]]["llegaron"] == 0 and p["id"] not in rechazados]

                tanda = list(pendientes)
                # Ritmo de persona: pausa al azar entre un prompt y el siguiente (config "pausa": [min, max] segundos).
                # Pegar uno por segundo es lo que hace un robot; Flow responde a eso con «actividad inusual».
                pausa = comun.config().get("pausa") or [0, 0]
                ritmo_txt = " con ritmo de persona (unos %d s entre uno y otro)" % round(sum(pausa) / 2) if pausa[1] > 0 and len(tanda) > 1 else ""
                for vuelta in (1, 2):
                    est.fase("pegando", "Pegando %d prompts%s…" % (len(tanda), ritmo_txt))
                    enviados = []
                    for k, p in enumerate(tanda):
                        if marcada:
                            break
                        if k and pausa[1] > 0:
                            await asyncio.sleep(random.uniform(pausa[0], pausa[1]))
                            if marcada:
                                break
                        try:
                            await pegar(p)
                            enviados.append(p["id"])
                        except _Marcada:
                            break
                        except Exception as e:  # noqa: BLE001
                            log("FALLO al pegar %s: %s" % (p["id"], str(e)[:200]))
                            est.prompt(p["id"], estado="cola", motivo="no se pudo pegar")
                            try:
                                await page.keyboard.press("Escape")
                                await abrir_editor()
                            except Exception as e2:  # noqa: BLE001
                                log("el editor no se recuperó: %s" % str(e2)[:120])
                    est.fase("esperando", "Esperando las imágenes…")
                    if marcada:
                        await asyncio.sleep(3)  # los rechazos llegan enseguida; lo que Flow sí aceptó sigue generándose
                    await esperar(enviados)
                    tanda = sin_imagen(pendientes)
                    if not tanda or marcada or vuelta == 2:
                        break
                    log("reintento de %d: %s" % (len(tanda), " ".join(p["id"] for p in tanda)))
                    try:
                        await abrir_editor()
                    except Exception as e:  # noqa: BLE001
                        log("el editor no se recuperó: %s" % str(e)[:120])
            await asyncio.sleep(1)
        except E.ProfileLockedError:
            return (4, "ocupado", "PERFIL EN USO: ya hay otro pegador (u otro Chrome) con el perfil «%s». Esperar a que termine." % perfil)
        except (E.AuthExpiredError, E.AuthMissingError, E.FlowAccountChooserError, E.FlowAccessUnavailableError) as e:
            return (2, "sin_sesion", "SIN SESIÓN de Flow en el perfil «%s» (%s). La persona corre:  gflow auth login --profile %s"
                    % (perfil, type(e).__name__, perfil))
        except Exception as e:  # noqa: BLE001
            if not marcada:
                detalle = getattr(e, "detail", None) or str(e)
                return (1, "error", "ERROR (%s): %s" % (type(e).__name__, " ".join(str(detalle).split())[:300]))
        return "marcada" if marcada else "ok"

    resultado, usados = "ok", []
    for k, perfil in enumerate(perfiles):
        pendientes = [p for p in prompts if est.por_id[p["id"]]["llegaron"] == 0 and p["id"] not in rechazados]
        if not pendientes:
            break
        usados.append(perfil)
        resultado = await sesion(perfil, pendientes)
        if resultado == "ok":
            break
        if k + 1 < len(perfiles):
            log("%s → sigo con el perfil de repuesto «%s»" % ("perfil marcado" if resultado == "marcada" else resultado[2], perfiles[k + 1]))

    total = sum(p["llegaron"] for p in est.d["prompts"])
    faltan = [p["id"] for p in est.d["prompts"] if p["llegaron"] == 0]
    for i in faltan:
        est.por_id[i].update(estado="falló", motivo=rechazados.get(i) or est.por_id[i]["motivo"] or "no llegó")
    resumen = "%d imágenes de %d prompts en %.0fs" % (total, len(prompts), time.time() - T0)
    if not faltan:
        return terminar(0, "listo", "LISTO: %s%s" % (resumen, " (perfiles: %s)" % ", ".join(usados) if len(usados) > 1 else ""))
    if resultado == "marcada":
        return terminar(3, "marcada", "CUENTA MARCADA por Flow (perfil %s). %s. Faltan: %s. NO insistir con ese perfil: sumar o usar un "
                        "perfil de repuesto (--perfil), o esperar 20-30 min y relanzar esos ids." % (", ".join(usados), resumen, " ".join(faltan)))
    if isinstance(resultado, tuple) and total == 0:
        return terminar(*resultado)
    motivos = "; ".join("%s: %s" % (i, est.por_id[i]["motivo"]) for i in faltan)
    return terminar(1, "incompleta", "FALTAN %d (%s). %s. Para repetir solo esos:  pegador.py %s %s"
                    % (len(faltan), motivos, resumen, cfg_path.name, " ".join(faltan)))


if __name__ == "__main__":
    args = sys.argv[1:]
    perfil = None
    if "--perfil" in args:
        k = args.index("--perfil")
        perfil = args[k + 1]
        del args[k:k + 2]
    banderas = {a for a in args if a.startswith("--")}
    args = [a for a in args if not a.startswith("--")]
    if not args:
        print(__doc__)
        sys.exit(5)
    if "--validar" in banderas:
        _base = Path(args[0]).resolve().parent
        try:
            _mal, _ps = validar(json.load(open(args[0], encoding="utf-8")), _base, set(args[1:]))
        except (OSError, ValueError) as _e:
            _mal, _ps = [str(_e)], []
        print("TANDA MAL ESCRITA:\n  - " + "\n  - ".join(_mal) if _mal else "tanda ok: %d prompts" % len(_ps))
        sys.exit(5 if _mal else 0)
    sys.exit(asyncio.run(correr(args[0], set(args[1:]), perfil, "--sin-tablero" not in banderas)))
