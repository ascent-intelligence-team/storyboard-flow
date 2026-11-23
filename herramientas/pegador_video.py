# -*- coding: utf-8 -*-
"""Pegador de VIDEO de Flow (20-11): un navegador, un proyecto; por cada clip sube su cuadro inicial, pega el prompt y
manda, sin esperar el anterior. Los ids salen de la respuesta del envío; los clips se bajan apenas Flow los da por
terminados (respuestas de estado). Correr con el python de gflow:
  D:/Herramientas/uv-tools/gflow-cli/Scripts/python.exe pegador_video.py clips.json
clips.json = {"profile": "trabajo", "model": "veo_3_1_lite", "duration": 6, "out": "clips",
              "max_creditos": 100, "creditos_por_clip": 5,
              "clips": [{"id": "c01", "frame": "pegador4/03.jpg", "text": "..." | "json": {...}}]}"""
import asyncio, json, re, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun  # noqa: E402,F401 - prepara las variables de gflow antes de importarlo

from gflow_cli._cli_helpers import _make_provider_dir, _resolve_profile
from gflow_cli.api.client import FlowApiClient
from gflow_cli.api.video import GenerateVideoRequest, Mode, VideoModel
from gflow_cli.api.transports.migrated_composer import MigratedComposer, read_credits
from gflow_cli.api.transports._mc_common import SUBMIT_RPCS, STATUS_RPCS, LISTING_RPC, url_rpcid
from gflow_cli.api.transports._mc_submit_observe import read_project_listing
from gflow_cli.api.transports.batchexecute import parse_frames, generation_record, _walk_lists, _is_record, _at
from gflow_cli.config import get_settings


def por_prompt(listado, pid, prompt):
    """Los clips del proyecto con EXACTAMENTE este prompt (para encontrar uno cuyo envío Flow no confirmó)."""
    out = []
    for node in _walk_lists(listado):
        if _is_record(node) and node[1] == pid and _at(node, 5, 1) == prompt:
            out.append(generation_record(LISTING_RPC, node, workflow_id=node[0]))
    return out

T0 = time.time()


def log(msg, archivo=None):
    s = "%s +%5.1fs %s" % (time.strftime("%H:%M:%S"), time.time() - T0, msg)
    print(s, flush=True)
    if archivo:
        with open(archivo, "a", encoding="utf-8") as f:
            f.write(s + "\n")


def texto(c):
    return c["text"] if "text" in c else json.dumps(c["json"], ensure_ascii=False)


async def main(cfg_path):
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    base = Path(cfg_path).resolve().parent
    out = (base / cfg.get("out", "clips")).resolve(); out.mkdir(parents=True, exist_ok=True)
    logf = base / cfg.get("log", "log.txt")
    solo = set(sys.argv[2:])
    clips = [c for c in cfg["clips"] if not solo or c["id"] in solo]
    ya = [c["id"] for c in clips if (out / ("%s.mp4" % c["id"])).exists()]
    if ya:  # un clip que ya está bajado NUNCA se vuelve a pagar
        log("ya están bajados (no se mandan): %s" % ", ".join(ya), logf)
        clips = [c for c in clips if c["id"] not in ya]
    # cada clip puede traer su "model" y "duration"; costos medidos con el saldo (21-11): Omni ~20, Lite ~5
    costos = {"omni_flash": 20, "omni_1_2_flash": 20, "veo_3_1_lite": 11, "veo_3_1_lite_lower_priority": 0}
    costos.update(cfg.get("creditos", {}))
    def costo(c):
        return costos.get(c.get("model", cfg.get("model", "veo_3_1_lite")), int(cfg.get("creditos_por_clip", 12)))
    tope, gasto, dentro = int(cfg.get("max_creditos", 100)), 0, []
    for c in clips:
        if gasto + costo(c) > tope:
            log("TOPE de créditos (%d): queda afuera %s" % (tope, c["id"]), logf); continue
        gasto += costo(c); dentro.append(c)
    clips = dentro
    profile = _resolve_profile(cfg.get("profile") or comun.config()["perfil"])
    log("PEGADOR VIDEO: %d clips · ~%d créditos" % (len(clips), gasto), logf)

    ids = {}       # media_id -> clip id
    flujo = {}     # media_id -> workflow id
    listos = {}    # media_id -> ruta bajada
    pendientes = []
    async with FlowApiClient(profile_dir=_make_provider_dir(profile), headless=get_settings().headless,
                             transport=None, out_dir=out) as client:
        pid = cfg.get("project")
        if not pid:  # se guarda en el json: las repeticiones caen en el MISMO proyecto y se pueden auditar
            pid = (await client.create_project(title=cfg.get("titulo", "pegador video"))).project_id
            cfg["project"] = pid
            json.dump(cfg, open(cfg_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        log("proyecto %s" % pid, logf)
        page = client.transport._page
        # antes de pagar: un clip que ya está generado en el proyecto (aunque no se haya bajado) no se vuelve a mandar
        if cfg.get("project"):
            listado0 = await read_project_listing(page, pid, budget_s=45)
            if listado0 is not None:
                hechos = [c for c in clips if por_prompt(listado0, pid, texto(c))]
                for c in hechos:
                    log("ya está generado en el proyecto (no se paga de nuevo, se baja): %s" % c["id"], logf)
                clips = [c for c in clips if c not in hechos]
                pendientes_listado = hechos
            else:
                pendientes_listado = []
        else:
            pendientes_listado = []
        actual = {"id": None}

        async def bajar(media_id, rec):
            for intento in range(4):  # la descarga falla a veces mientras la página sube otro cuadro: se reintenta
                try:
                    body = await comp.clip_bytes(page, rec)  # la misma descarga que usa gflow (sin gastar)
                    dst = out / ("%s.mp4" % ids.get(media_id, media_id[:8]))
                    dst.write_bytes(body)
                    listos[media_id] = dst
                    log("bajado %s (%d KB)" % (dst.name, dst.stat().st_size // 1024), logf)
                    return
                except Exception as e:  # noqa: BLE001
                    error = str(e)[:120]
                    await asyncio.sleep(15)
            log("no bajó %s (%s) tras 4 intentos: rescatar con rescatar_clips.py %s" % (ids.get(media_id, "?"), media_id, error), logf)

        async def on_response(response):
            try:
                rid = url_rpcid(str(response.url))
                if rid not in SUBMIT_RPCS and rid not in STATUS_RPCS:
                    return
                txt = await response.text()
                if "UNUSUAL_ACTIVITY" in txt or response.status != 200:
                    log("Flow RECHAZÓ: HTTP %s %s" % (response.status, " ".join(txt[:200].split())), logf)
                    return
                if "PUBLIC_ERROR" in txt:  # puede ser de OTRA tarea de la lista: se avisa pero se sigue leyendo
                    log("aviso de Flow (PUBLIC_ERROR en una respuesta de %s): sigo leyendo" % rid, logf)
                for rpc, payload in parse_frames(txt):
                    if rpc in SUBMIT_RPCS and actual["id"]:
                        rec = generation_record(rpc, payload)
                        ids[rec.media_id] = actual["id"]; flujo[rec.media_id] = rec.workflow_id
                        log("aceptado %s -> %s (tarea %s)" % (actual["id"], rec.media_id, rec.workflow_id), logf)
                    elif rpc in STATUS_RPCS:
                        for mid in list(ids):
                            if mid in listos or mid in pendientes:
                                continue
                            try:
                                rec = generation_record(rpc, payload, workflow_id=flujo[mid])  # el estado se busca por TAREA, no por clip
                            except Exception:  # noqa: BLE001
                                continue
                            if rec.is_done:
                                pendientes.append(mid)
                                asyncio.ensure_future(bajar(mid, rec))
                            elif rec.status not in (None,) and not rec.is_done and rec.status >= 4:
                                crudo = json.dumps(payload, ensure_ascii=False)
                                k = crudo.find(flujo[mid])
                                motivo = re.findall(r"[A-Z][A-Z_]{8,}", crudo[k:k + 3000]) if k >= 0 else []
                                log("FALLÓ en Flow %s (estado %s) motivo: %s · %s" % (ids[mid], rec.status, sorted(set(motivo)),
                                    " ".join(crudo[k:k + 600].split())), logf)
                                listos[mid] = None
            except Exception as e:  # noqa: BLE001
                log("respuesta ilegible: %s" % str(e)[:120], logf)

        comp = MigratedComposer()
        try:
            saldo0 = (await read_credits(page)).credits
            log("saldo al arrancar: %d créditos" % saldo0, logf)
        except Exception as e:  # noqa: BLE001
            saldo0 = None; log("no pude leer el saldo: %s" % str(e)[:100], logf)
        page.on("response", on_response)
        await comp.ensure_editor_for(page, pid, needs_classic=True)
        sin_conf = list(pendientes_listado)  # no confirmados o ya generados: se buscan en el proyecto, NUNCA se reenvían
        for _ in range(3):  # cartel de Flow tapando el editor
            ov = page.locator("div.cdk-overlay-pane")
            if not await ov.count():
                break
            await page.keyboard.press("Escape"); await page.wait_for_timeout(800)
        ajuste = None
        enviados = 0

        def clave(c):
            return (c.get("model", cfg.get("model", "veo_3_1_lite")), int(c.get("duration", cfg.get("duration", 6))))
        clips.sort(key=clave)  # agrupados por modelo y duración: los ajustes de Flow se tocan lo menos posible

        async def pegar(c):
            nonlocal ajuste
            modelo = VideoModel(clave(c)[0]); dur = clave(c)[1]
            req = GenerateVideoRequest(prompt=texto(c), mode=Mode.I2V, model=modelo, duration=dur,
                                       start_image=(base / c["frame"]).resolve())
            if ajuste != (modelo, dur):  # el modelo y la duración se cambian solo cuando cambian
                await comp.apply_video_settings(page, req); ajuste = (modelo, dur)
                log("ajustes: %s · %ss" % (modelo.value, dur), logf)
            await comp.attach_start_frame(page, pid, req.start_image)
            await comp.send_prompt(page, req.prompt)
            submit = await comp._pre_submit_gate(page)
            for _ in range(60):
                if await submit.is_enabled():
                    break
                await asyncio.sleep(0.25)
            actual["id"] = c["id"]
            await submit.click()
            for _ in range(180):  # espera que Flow confirme ESTE clip (máx 45 s): recargar antes puede cortar un envío lento
                if c["id"] in ids.values():
                    return
                await asyncio.sleep(0.25)
            log("Flow no confirmó %s en 45 s: lo busco al final en el proyecto (no se reenvía)" % c["id"], logf)
            sin_conf.append(c)
            await recargar()

        async def recargar():
            nonlocal ajuste
            try:
                await page.keyboard.press("Escape")
                await comp.ensure_editor_for(page, pid, needs_classic=True)
            except Exception as e:  # noqa: BLE001
                log("no pude recargar el editor: %s" % str(e)[:120], logf)
            ajuste = None

        for c in clips:
            t = time.time()
            for intento in (1, 2):  # si Flow se traba (aviso tapando, ajustes que no aparecen), recarga y reintenta una vez
                try:
                    await pegar(c)
                    enviados += 1
                    log("pegado %s (%.1fs)" % (c["id"], time.time() - t), logf)
                    break
                except Exception as e:  # noqa: BLE001
                    log("FALLO al pegar %s (intento %d): %s" % (c["id"], intento, str(e)[:160]), logf)
                    try:
                        await page.screenshot(path=str(base / ("_fallo_%s.png" % c["id"])))
                    except Exception:  # noqa: BLE001
                        pass
                    await recargar()

        fin = time.time() + 600
        while time.time() < fin and len(listos) < len(ids):  # espera los confirmados
            await asyncio.sleep(3)

        # los no confirmados: Flow los generó (y cobró) igual. Se buscan por su prompt en el listado del proyecto.
        fin = time.time() + 420
        while sin_conf and time.time() < fin:
            listado = await read_project_listing(page, pid, budget_s=45)
            if listado is None:
                log("el listado del proyecto no respondió: reintento", logf); await asyncio.sleep(10); continue
            for c in list(sin_conf):
                recs = por_prompt(listado, pid, texto(c))
                if not recs:
                    continue
                rec = recs[0]
                if len(recs) > 1:
                    log("OJO: %s está %d veces en el proyecto (se pagó más de una vez)" % (c["id"], len(recs)), logf)
                if rec.is_done:
                    ids[rec.media_id] = c["id"]
                    log("encontrado en el proyecto %s -> %s" % (c["id"], rec.media_id), logf)
                    await bajar(rec.media_id, GenerationRecordFrom(rec, pid))
                    sin_conf.remove(c)
                elif rec.is_failed:
                    log("FALLÓ en Flow %s (encontrado en el proyecto)" % c["id"], logf); sin_conf.remove(c)
            if sin_conf:
                await asyncio.sleep(20)
        for c in sin_conf:
            log("NO APARECE en el proyecto %s: Flow no lo generó (no se cobró). Se puede mandar de nuevo." % c["id"], logf)
        await asyncio.sleep(2)
        try:
            saldo1 = (await read_credits(page)).credits
            log("saldo al terminar: %d · gastado en esta tanda: %s" % (saldo1, (saldo0 - saldo1) if saldo0 else "?"), logf)
        except Exception as e:  # noqa: BLE001
            log("no pude leer el saldo final: %s" % str(e)[:100], logf)
    ok = [p for p in listos.values() if p]
    log("FIN VIDEO: %d de %d clips en %.0fs" % (len(ok), len(clips), time.time() - T0), logf)


def GenerationRecordFrom(rec, pid):
    """El registro del listado con el proyecto puesto, para descargarlo como cualquier otro."""
    from gflow_cli.api.transports.batchexecute import GenerationRecord
    return GenerationRecord(workflow_id=rec.workflow_id, project_id=pid, media_id=rec.media_id, status=rec.status)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
