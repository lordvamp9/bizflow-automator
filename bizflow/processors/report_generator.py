from __future__ import annotations

import webbrowser
from datetime import datetime
from pathlib import Path

import pandas as pd
from jinja2 import Environment, FileSystemLoader

from bizflow.paths import get_templates_dir


def _to_float(value) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def process(config: dict) -> dict:
    input_file = config["input_file"]
    if str(input_file).lower().endswith(".csv"):
        df = pd.read_csv(input_file)
    else:
        df = pd.read_excel(input_file)

    for col in config.get("summary_columns", []):
        if col in df.columns and not pd.api.types.is_numeric_dtype(df[col]):
            try:
                cleaned = (
                    df[col]
                    .astype(str)
                    .str.replace(".", "", regex=False)
                    .str.replace(",", ".", regex=False)
                )
                df[col] = pd.to_numeric(cleaned, errors="coerce")
            except Exception:
                pass

    summary = {}
    for col in config.get("summary_columns", []):
        if col in df.columns and pd.api.types.is_numeric_dtype(df[col]):
            summary[col] = {
                "total": _to_float(df[col].sum()),
                "promedio": _to_float(df[col].mean()),
                "maximo": _to_float(df[col].max()),
                "minimo": _to_float(df[col].min()),
            }

    group_data = None
    if group_by := config.get("group_by"):
        if group_by in df.columns:
            num_cols = [
                c
                for c in config.get("summary_columns", [])
                if c in df.columns and pd.api.types.is_numeric_dtype(df[c])
            ]
            if num_cols:
                grouped = df.groupby(group_by)[num_cols].sum().reset_index()
                group_data = grouped.to_dict("records")

    env = Environment(loader=FileSystemLoader(str(get_templates_dir())))
    template = env.get_template("report.html.j2")

    html = template.render(
        title=config.get("title", "Reporte BizFlow"),
        generated_at=datetime.now().strftime("%Y-%m-%d %H:%M"),
        total_records=len(df),
        columns=list(df.columns),
        rows=df.head(500).fillna("").to_dict("records"),
        summary=summary,
        group_by=config.get("group_by"),
        group_data=group_data,
    )

    output_path = Path(config["output_file"])
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html, encoding="utf-8")

    if config.get("open_browser", False):
        webbrowser.open(f"file://{output_path.resolve()}")

    return {
        "files_processed": 1,
        "records_extracted": len(df),
        "output": str(output_path),
    }
