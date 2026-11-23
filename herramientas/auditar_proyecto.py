# -*- coding: utf-8 -*-
"""Cuenta cuántas veces se generó cada clip de un clips.json en su proyecto de Flow (no gasta nada).
Sirve para ver qué se pagó de más y para bajar lo que quedó sin bajar.
  python auditar_proyecto.py clips.json <proyecto> [--bajar]      (perfil del json)"""
import asyncio, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun  # noqa: E402,F401 - prepara las variables de gflow
from gflow_cli._cli_helpers import _make_provider_dir, _resolve_profile
from gflow_cli.api.client import FlowApiClient
from gflow_cli.api.transports.migrated_composer import MigratedComposer
from gflow_cli.api.transports._mc_submit_observe import read_project_listing
from gflow_cli.api.transports.batchexecute import GenerationRecord
from gflow_cli.config import get_settings
sys.path.insert(0, str(Path(__file__).parent))
from pegador_video import por_prompt, texto  # noqa: E402


async def main(cfg_path, pid, bajar):
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    out = Path(cfg_path).resolve().parent / cfg.get("out", "clips")
    async with FlowApiClient(profile_dir=_make_provider_dir(_resolve_profile(cfg.get("profile", "trabajo"))),
                             headless=get_settings().headless, transport=None, out_dir=out) as client:
        page = client.transport._page
        listado = await read_project_listing(page, pid, budget_s=60)
        if listado is None:
            print("el listado no respondió"); return
        comp = MigratedComposer()
        total = 0
        for c in cfg["clips"]:
            recs = por_prompt(listado, pid, texto(c))
            total += len(recs)
            tiene = (out / ("%s.mp4" % c["id"])).exists()
            print("%-16s generado %d vez/veces · %s" % (c["id"], len(recs), "bajado" if tiene else "SIN BAJAR"), flush=True)
            if bajar and recs and not tiene and recs[0].is_done:
                if not page.url.startswith("https://flow"):
                    await comp.ensure_editor_for(page, pid, needs_classic=False)
                r = recs[0]
                body = await comp.clip_bytes(page, GenerationRecord(workflow_id=r.workflow_id, project_id=pid, media_id=r.media_id, status=r.status))
                (out / ("%s.mp4" % c["id"])).write_bytes(body); print("   bajado", c["id"], flush=True)
        print("generaciones en total:", total)


asyncio.run(main(sys.argv[1], sys.argv[2], "--bajar" in sys.argv))
