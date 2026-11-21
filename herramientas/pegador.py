# -*- coding: utf-8 -*-
"""Pegador de IMÁGENES de Flow: un navegador (fuera de pantalla), un proyecto, una cuenta; los prompts se pegan
SEGUIDOS sin esperar el resultado de cada uno, como una persona copiando y pegando. Cada imagen se baja apenas llega
y se nombra con el id de su prompt (P1A_1.jpg, P1A_2.jpg...).
Correr con el python de gflow (ver SKILL.md):  <gflow-python> pegador.py tanda.json [P1A P3B ...]
  (los ids al final = repetir solo esos prompts)
tanda.json = {"profile": "trabajo", "project": "<id opcional>", "out": "sb", "count": 2,
              "refs": ["creadora.jpg", "frasco.jpg"],          refs por defecto de cada prompt
              "prompts": [{"id": "P1A", "refs": [...] (opcional, REEMPLAZA las de arriba; [] = sin refs),
                           "json": {...} | "text": "..."}]}"""
import asyncio, json, re, sys, time, urllib.parse, urllib.request
from pathlib import Path

from gflow_cli._cli_helpers import _make_provider_dir, _resolve_profile
from gflow_cli.api.client import FlowApiClient
from gflow_cli.api.image import GenerateImageRequest, ImageRef
from gflow_cli.api.transports.migrated_composer import MigratedComposer
from gflow_cli.api.transports._mc_common import IMAGE_SUBMIT_RPC, url_rpcid
from gflow_cli.api.transports.batchexecute import image_records, parse_frames
from gflow_cli.config import get_settings

T0 = time.time()


def log(msg, archivo=None):
    s = "%s +%5.1fs %s" % (time.strftime("%H:%M:%S"), time.time() - T0, msg)
    print(s, flush=True)
    if archivo:
        with open(archivo, "a", encoding="utf-8") as f:
            f.write(s + "\n")


def texto(p):
    return p["text"] if "text" in p else json.dumps(p["json"], ensure_ascii=False)


def plano(s):
    """Texto reducido a letras y números, para reconocer qué prompt viaja en cada pedido."""
    s = re.sub(r"\\+u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), s)
    return re.sub(r"[^0-9a-záéíóúñü]", "", s.lower())


async def main(cfg_path, solo):
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    base = Path(cfg_path).resolve().parent
    out = (base / cfg.get("out", "sb")).resolve(); out.mkdir(parents=True, exist_ok=True)
    logf = base / cfg.get("log", "log.txt")
    count = int(cfg.get("count", 1))
    prompts = [p for p in cfg["prompts"] if not solo or p["id"] in solo]
    defecto = [str(r) for r in cfg.get("refs", [])]
    refs_de = {p["id"]: tuple((base / r).resolve() for r in p.get("refs", defecto)) for p in prompts}
    firma = {}
    planos_ = {p["id"]: plano(texto(p)) for p in prompts}
    for i, t in planos_.items():  # un pedazo del texto que SOLO tiene este prompt, para reconocer su respuesta
        otros = [o for j, o in planos_.items() if j != i]
        firma[i] = next((t[k:k + 50] for k in range(0, max(1, len(t) - 50), 10)
                         if not any(t[k:k + 50] in o for o in otros)), t[:50])
    profile = _resolve_profile(cfg.get("profile", "trabajo"))
    log("PEGADOR: %d prompts x %d" % (len(prompts), count), logf)

    llegadas = []
    vistos = {}
    async with FlowApiClient(profile_dir=_make_provider_dir(profile), headless=get_settings().headless,
                             transport=None, out_dir=out) as client:
        pid = cfg.get("project")
        if not pid:
            pid = (await client.create_project(title=cfg.get("titulo", "storyboard %s" % time.strftime("%d-%m %H:%M")))).project_id
            cfg["project"] = pid  # se guarda: las repeticiones caen en el mismo proyecto y reusan las subidas
            json.dump(cfg, open(cfg_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        log("proyecto %s" % pid, logf)
        page = client.transport._page

        async def on_response(response):
            try:
                if url_rpcid(str(response.url)) != IMAGE_SUBMIT_RPC:
                    return
                txt = await response.text()
                if response.status != 200 or "UNUSUAL_ACTIVITY" in txt or "PUBLIC_ERROR" in txt:
                    log("Flow RECHAZÓ un pedido: HTTP %s %s" % (response.status, " ".join(txt[:200].split())), logf)
                    return
                cuerpo = plano(urllib.parse.unquote_plus(response.request.post_data or ""))
                quien = next((i for i, f in firma.items() if f and f in cuerpo), None) or "img"
                for rpcid, payload in parse_frames(txt):
                    if rpcid != IMAGE_SUBMIT_RPC:
                        continue
                    for r in image_records(rpcid, payload):
                        if getattr(r, "image_url", None):
                            vistos[quien] = vistos.get(quien, 0) + 1
                            dst = out / ("%s_%d.jpg" % (quien, vistos[quien]))
                            asyncio.get_running_loop().run_in_executor(None, urllib.request.urlretrieve, r.image_url, str(dst))
                        llegadas.append(r)
                    log("llegó %s · total %d" % (quien, len(llegadas)), logf)
            except Exception as e:  # noqa: BLE001
                log("respuesta ilegible: %s" % e, logf)

        page.on("response", on_response)
        comp = MigratedComposer()
        await comp.ensure_editor_for(page, pid, needs_classic=True)
        for _ in range(3):  # cartel de Flow tapando el editor: se anota y se cierra
            ov = page.locator("div.cdk-overlay-pane")
            if not await ov.count():
                break
            try:
                txt = " ".join((await ov.first.inner_text(timeout=2000)).split())[:300]
            except Exception:  # noqa: BLE001
                txt = "?"
            log("CARTEL de Flow: %s" % txt, logf)
            await page.keyboard.press("Escape"); await page.wait_for_timeout(800)
        await comp.apply_image_settings(page, GenerateImageRequest(prompt=texto(prompts[0]), count=count, ref_paths=()))

        # todas las referencias se suben UNA vez al arrancar; después cada prompt solo las menciona
        subidas = {}
        for r in sorted({r for rs in refs_de.values() for r in rs}):
            t = time.time()
            try:
                subidas[r] = await comp.upload(page, pid, r)
                log("subida %s (%.1fs)" % (r.name, time.time() - t), logf)
            except Exception as e:  # noqa: BLE001
                log("no subió %s: %s" % (r.name, str(e)[:120]), logf)
        log("editor listo", logf)

        enviados = 0
        for p in prompts:
            t = time.time()
            mis = refs_de[p["id"]]
            try:
                if mis:
                    try:
                        # se mencionan por su nombre único en el buscador @ (no por la grilla, que se corre
                        # cuando llegan imágenes nuevas y "pierde" las refs subidas al principio)
                        await comp.clear_composer(page)
                        for i, r in enumerate(mis, start=1):
                            await comp._mention_by_name(page, subidas[r][1], expect_chips=i)
                    except Exception as e:  # noqa: BLE001
                        log("no reusó las refs de %s (%s): se suben" % (p["id"], str(e)[:80]), logf)
                        await comp.clear_composer(page)
                        ids = await comp.attach_references(page, pid, mis)
                        for r, mid in zip(mis, ids):
                            subidas[r] = (mid, subidas.get(r, ("", r.stem))[1])
                await comp.send_prompt(page, texto(p), append=bool(mis))
                submit = await comp._pre_submit_gate(page)
                for _ in range(60):
                    if await submit.is_enabled():
                        break
                    await asyncio.sleep(0.25)
                await submit.click()
                enviados += 1
                log("pegado %s (%.1fs)" % (p["id"], time.time() - t), logf)
            except Exception as e:  # noqa: BLE001
                log("FALLO al pegar %s: %s" % (p["id"], str(e)[:200]), logf)

        esperado = enviados * count
        fin = time.time() + 240
        while len(llegadas) < esperado and time.time() < fin:
            await asyncio.sleep(1)
        log("respuestas: %d de %d" % (len(llegadas), esperado), logf)
    await asyncio.sleep(3)
    log("FIN: %d imágenes en %.0fs" % (len(llegadas), time.time() - T0), logf)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], set(sys.argv[2:])))
