# -*- coding: utf-8 -*-
"""Pegador de VIDEO de Flow (20-11): un navegador, un proyecto; por cada clip sube su cuadro inicial, pega el prompt y
manda, sin esperar el anterior. Los ids salen de la respuesta del envío; los clips se bajan apenas Flow los da por
terminados (respuestas de estado). Correr con el python de gflow:
  D:/Herramientas/uv-tools/gflow-cli/Scripts/python.exe pegador_video.py clips.json
clips.json = {"profile": "trabajo", "model": "veo_3_1_lite", "duration": 6, "out": "clips",
              "max_creditos": 100, "creditos_por_clip": 5,
              "clips": [{"id": "c01", "frame": "pegador4/03.jpg", "text": "..." | "json": {...}}]}"""
import asyncio, json, sys, time
from pathlib import Path

from gflow_cli._cli_helpers import _make_provider_dir, _resolve_profile
from gflow_cli.api.client import FlowApiClient
from gflow_cli.api.video import GenerateVideoRequest, Mode, VideoModel
from gflow_cli.api.transports.migrated_composer import MigratedComposer
from gflow_cli.api.transports._mc_common import SUBMIT_RPCS, STATUS_RPCS, url_rpcid
from gflow_cli.api.transports.batchexecute import parse_frames, generation_record
from gflow_cli.config import get_settings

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
    clips = cfg["clips"]
    tope = int(cfg.get("max_creditos", 100)) // int(cfg.get("creditos_por_clip", 5))
    if len(clips) > tope:
        log("TOPE de créditos: se mandan %d de %d clips" % (tope, len(clips)), logf); clips = clips[:tope]
    model = VideoModel(cfg.get("model", "veo_3_1_lite"))
    profile = _resolve_profile(cfg.get("profile", "trabajo"))
    log("PEGADOR VIDEO: %d clips · %s · %ss" % (len(clips), model.value, cfg.get("duration", 6)), logf)

    ids = {}       # media_id -> clip id
    flujo = {}     # media_id -> workflow id
    listos = {}    # media_id -> ruta bajada
    pendientes = []
    async with FlowApiClient(profile_dir=_make_provider_dir(profile), headless=get_settings().headless,
                             transport=None, out_dir=out) as client:
        pid = cfg.get("project") or (await client.create_project(title=cfg.get("titulo", "pegador video"))).project_id
        log("proyecto %s" % pid, logf)
        page = client.transport._page
        actual = {"id": None}

        async def bajar(media_id, rec):
            try:
                body = await comp.clip_bytes(page, rec)  # la misma descarga que usa gflow (sin gastar)
                dst = out / ("%s.mp4" % ids.get(media_id, media_id[:8]))
                dst.write_bytes(body)
                listos[media_id] = dst
                log("bajado %s (%d KB)" % (dst.name, dst.stat().st_size // 1024), logf)
            except Exception as e:  # noqa: BLE001
                log("no bajó %s: %s" % (media_id, str(e)[:120]), logf)

        async def on_response(response):
            try:
                rid = url_rpcid(str(response.url))
                if rid not in SUBMIT_RPCS and rid not in STATUS_RPCS:
                    return
                txt = await response.text()
                if "UNUSUAL_ACTIVITY" in txt or "PUBLIC_ERROR" in txt or response.status != 200:
                    log("Flow RECHAZÓ: HTTP %s %s" % (response.status, " ".join(txt[:200].split())), logf)
                    return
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
                                log("FALLÓ en Flow %s (estado %s)" % (ids[mid], rec.status), logf)
                                listos[mid] = None
            except Exception as e:  # noqa: BLE001
                log("respuesta ilegible: %s" % str(e)[:120], logf)

        comp = MigratedComposer()
        page.on("response", on_response)
        await comp.ensure_editor_for(page, pid, needs_classic=True)
        for _ in range(3):  # cartel de Flow tapando el editor
            ov = page.locator("div.cdk-overlay-pane")
            if not await ov.count():
                break
            await page.keyboard.press("Escape"); await page.wait_for_timeout(800)
        primera = True
        enviados = 0
        for c in clips:
            t = time.time()
            req = GenerateVideoRequest(prompt=texto(c), mode=Mode.I2V, model=model, duration=cfg.get("duration", 6),
                                       start_image=(base / c["frame"]).resolve())
            try:
                if primera:
                    await comp.apply_video_settings(page, req); primera = False
                await comp.attach_start_frame(page, pid, req.start_image)
                await comp.send_prompt(page, req.prompt)
                submit = await comp._pre_submit_gate(page)
                for _ in range(60):
                    if await submit.is_enabled():
                        break
                    await asyncio.sleep(0.25)
                actual["id"] = c["id"]
                await submit.click()
                for _ in range(60):  # espera que Flow confirme ESTE clip antes de pasar al siguiente (máx 15 s)
                    if c["id"] in ids.values():
                        break
                    await asyncio.sleep(0.25)
                else:
                    log("Flow no confirmó %s en 15 s (revisar el proyecto antes de repetir)" % c["id"], logf)
                enviados += 1
                log("pegado %s (%.1fs)" % (c["id"], time.time() - t), logf)
            except Exception as e:  # noqa: BLE001
                log("FALLO al pegar %s: %s" % (c["id"], str(e)[:200]), logf)

        fin = time.time() + 600
        while time.time() < fin and len(listos) < enviados:  # espera TODOS los pegados, no solo los que ya confirmó
            await asyncio.sleep(3)
            if not ids and time.time() - T0 > 120:
                break
        await asyncio.sleep(2)
    ok = [p for p in listos.values() if p]
    log("FIN VIDEO: %d de %d clips en %.0fs" % (len(ok), len(clips), time.time() - T0), logf)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
