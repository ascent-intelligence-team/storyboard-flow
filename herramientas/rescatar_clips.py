# -*- coding: utf-8 -*-
"""Baja clips ya generados de un proyecto de Flow sin gastar créditos.
  python rescatar_clips.py <proyecto> <carpeta> nombre=mediaid ...       baja esos clips por su media id
  python rescatar_clips.py <proyecto> <carpeta> --nuevos <log_clips.txt>  baja los clips del proyecto que el log no tiene
                                                                         (los «no confirmó») y los «no bajó»
Perfil: variable GFLOW_PERFIL (por defecto «trabajo»)."""
import asyncio, os, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun  # noqa: E402,F401 - prepara las variables de gflow
from gflow_cli._cli_helpers import _make_provider_dir, _resolve_profile
from gflow_cli.api.client import FlowApiClient
from gflow_cli.api.transports.migrated_composer import MigratedComposer
from gflow_cli.api.transports.batchexecute import GenerationRecord
from gflow_cli.config import get_settings

UUID = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"


async def main(pid, out, args):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    perfil = _resolve_profile(os.environ.get("GFLOW_PERFIL", "trabajo"))
    async with FlowApiClient(profile_dir=_make_provider_dir(perfil), headless=get_settings().headless,
                             transport=None, out_dir=out) as client:
        page = client.transport._page
        comp = MigratedComposer()
        await comp.ensure_editor_for(page, pid, needs_classic=False)
        if args and args[0] == "--nuevos":
            log = open(args[1], encoding="utf-8").read()
            conocidos = set(re.findall(r"-> (%s)" % UUID, log))
            no_bajo = set(re.findall(r"no bajó (%s)" % UUID, log))
            await page.wait_for_timeout(6000)
            en_grilla = await page.evaluate(
                "() => [...new Set([...document.querySelectorAll('[data-media-id]')].map(e => e.getAttribute('data-media-id')))]")
            pares = ["nuevo_%s=%s" % (m[:8], m) for m in en_grilla if m not in conocidos]
            pares += ["rescate_%s=%s" % (m[:8], m) for m in no_bajo]
            print("en la grilla: %d · a revisar: %d" % (len(en_grilla), len(pares)), flush=True)
        else:
            pares = args
        for par in pares:
            nombre, mid = par.split("=")
            try:
                body = await comp.clip_bytes(page, GenerationRecord(workflow_id="", project_id=pid, media_id=mid, status=None))
                (out / (nombre + ".mp4")).write_bytes(body)
                print(nombre, len(body) // 1024, "KB", flush=True)
            except Exception as e:  # noqa: BLE001
                print(nombre, "no es clip o no bajó:", str(e)[:600], flush=True)


asyncio.run(main(sys.argv[1], sys.argv[2], sys.argv[3:]))
