from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Optional

import yaml


@dataclass
class FlowStep:
    name: str
    type: str
    config: dict


@dataclass
class Flow:
    name: str
    description: str
    steps: list[FlowStep]
    output_dir: str = "./output"
    raw: dict = field(default_factory=dict)


def load_flow(yaml_path: Path) -> Flow:
    with open(yaml_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    steps = [
        FlowStep(name=s["name"], type=s["type"], config=s.get("config", {}))
        for s in data.get("steps", [])
    ]
    return Flow(
        name=data.get("name", yaml_path.stem),
        description=data.get("description", ""),
        steps=steps,
        output_dir=data.get("output_dir", "./output"),
        raw=data,
    )


def execute_step(step: FlowStep) -> dict:
    if step.type == "pdf_extract":
        from bizflow.processors.pdf_processor import process
    elif step.type == "excel_transform":
        from bizflow.processors.excel_processor import process
    elif step.type == "report":
        from bizflow.processors.report_generator import process
    elif step.type == "email":
        from bizflow.processors.email_sender import process
    else:
        return {"error": f"Tipo de paso desconocido: {step.type}"}

    try:
        return process(step.config)
    except Exception as exc:
        return {"error": f"{step.name}: {exc}"}


def run_flow(flow: Flow, progress_callback: Optional[Callable] = None) -> dict:
    results = {
        "files_processed": 0,
        "records_extracted": 0,
        "outputs": [],
        "errors": [],
    }

    total = len(flow.steps)
    for i, step in enumerate(flow.steps):
        if progress_callback:
            progress_callback(step.name, i + 1, total, f"Ejecutando {step.name}...")

        r = execute_step(step)
        results["files_processed"] += int(r.get("files_processed", 0) or 0)
        results["records_extracted"] += int(r.get("records_extracted", 0) or 0)
        if r.get("output"):
            results["outputs"].append(r["output"])
        if r.get("error"):
            results["errors"].append(r["error"])

    return results
