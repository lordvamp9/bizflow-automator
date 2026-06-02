from __future__ import annotations

from pathlib import Path

import yaml
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates

from bizflow.paths import get_flows_dir, get_templates_dir

app = FastAPI(title="BizFlow API", version="1.0.0")
templates = Jinja2Templates(directory=str(get_templates_dir()))


def _flows_dir() -> Path:
    import os

    env_dir = os.environ.get("BIZFLOW_FLOWS_DIR")
    if env_dir:
        return Path(env_dir)
    local = Path("./examples/flows")
    if local.exists():
        return local
    return get_flows_dir()


def _load_flows() -> list[dict]:
    flows = []
    for f in sorted(_flows_dir().glob("*.yaml")):
        try:
            with open(f, "r", encoding="utf-8") as fp:
                data = yaml.safe_load(fp) or {}
            flows.append(
                {
                    "name": f.stem,
                    "description": data.get("description", ""),
                    "steps": len(data.get("steps", [])),
                }
            )
        except Exception:
            flows.append({"name": f.stem, "description": "", "steps": 0})
    return flows


@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    from bizflow.database import init_db, list_runs

    init_db()
    runs = list_runs(limit=50)
    flows = _load_flows()

    stats = {
        "total_runs": len(runs),
        "success": sum(1 for r in runs if r.status == "success"),
        "failed": sum(1 for r in runs if r.status == "failed"),
        "running": sum(1 for r in runs if r.status == "running"),
        "total_files": sum(r.files_processed for r in runs),
        "total_records": sum(r.records_extracted for r in runs),
    }
    return templates.TemplateResponse(
        "dashboard.html.j2",
        {"request": request, "runs": runs, "flows": flows, "stats": stats},
    )


@app.get("/api/runs")
async def get_runs(limit: int = 20):
    from bizflow.database import init_db, list_runs

    init_db()
    runs = list_runs(limit=limit)
    return JSONResponse(
        [
            {
                "id": r.id,
                "flow_name": r.flow_name,
                "status": r.status,
                "started_at": r.started_at.isoformat() if r.started_at else None,
                "finished_at": r.finished_at.isoformat() if r.finished_at else None,
                "duration_seconds": r.duration_seconds,
                "files_processed": r.files_processed,
                "records_extracted": r.records_extracted,
                "output_path": r.output_path,
                "error_message": r.error_message,
            }
            for r in runs
        ]
    )


@app.get("/api/stats")
async def get_stats():
    from bizflow.database import init_db, list_runs

    init_db()
    runs = list_runs(limit=200)
    return {
        "total_runs": len(runs),
        "success": sum(1 for r in runs if r.status == "success"),
        "failed": sum(1 for r in runs if r.status == "failed"),
        "running": sum(1 for r in runs if r.status == "running"),
        "total_files": sum(r.files_processed for r in runs),
        "total_records": sum(r.records_extracted for r in runs),
    }


@app.get("/api/flows")
async def get_flows():
    return _load_flows()


@app.post("/api/run/{flow_name}")
async def trigger_run(flow_name: str):
    import subprocess
    import sys

    yaml_path = _flows_dir() / f"{flow_name}.yaml"
    if not yaml_path.exists():
        return JSONResponse(
            {"status": "error", "message": f"Flow no encontrado: {flow_name}"},
            status_code=404,
        )

    subprocess.Popen(
        [sys.executable, "-m", "bizflow.cli", "run", flow_name],
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    return {"status": "started", "flow": flow_name}
