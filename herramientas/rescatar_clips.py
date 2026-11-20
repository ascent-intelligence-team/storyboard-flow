# -*- coding: utf-8 -*-
"""Baja clips ya generados de un proyecto de Flow por su media id (no gasta créditos).
python rescatar_clips.py <proyecto> <carpeta> nombre=mediaid ..."""
import asyncio, os, sys
from pathlib import Path
from gflow_cli._cli_helpers import _make_provider_dir, _resolve_profile
from gflow_cli.api.client import FlowApiClient
from gflow_cli.api.transports.migrated_composer import MigratedComposer
from gflow_cli.api.transports.batchexecute import GenerationRecord
from gflow_cli.config import get_settings


async def main(pid, out, pares):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    async with FlowApiClient(profile_dir=_make_provider_dir(_resolve_profile(os.environ.get("GFLOW_PERFIL", "trabajo"))), headless=get_settings().headless,
                             transport=None, out_dir=out) as client:
        page = client.transport._page
        comp = MigratedComposer()
        await comp.ensure_editor_for(page, pid, needs_classic=False)
        for par in pares:
            nombre, mid = par.split("=")
            try:
                body = await comp.clip_bytes(page, GenerationRecord(workflow_id="", project_id=pid, media_id=mid, status=None))
                (out / (nombre + ".mp4")).write_bytes(body)
                print(nombre, len(body) // 1024, "KB", flush=True)
            except Exception as e:  # noqa: BLE001
                print(nombre, "FALLO", str(e)[:200], flush=True)


asyncio.run(main(sys.argv[1], sys.argv[2], sys.argv[3:]))
