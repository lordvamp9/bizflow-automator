from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd


TRANSFORMATIONS = {
    "uppercase": lambda df, col: df[col].astype(str).str.upper(),
    "lowercase": lambda df, col: df[col].astype(str).str.lower(),
    "strip": lambda df, col: df[col].astype(str).str.strip(),
    "fill_empty": lambda df, col, val="": df[col].fillna(val),
}


def process(config: dict) -> dict:
    df = pd.read_excel(config["input_file"], sheet_name=config.get("sheet", 0))

    if renames := config.get("rename_columns"):
        df = df.rename(columns=renames)

    for f in config.get("filters", []):
        col, op, val = f["column"], f["operator"], f["value"]
        if col not in df.columns:
            continue
        if op == ">":
            df = df[df[col] > val]
        elif op == "<":
            df = df[df[col] < val]
        elif op == ">=":
            df = df[df[col] >= val]
        elif op == "<=":
            df = df[df[col] <= val]
        elif op == "==":
            df = df[df[col] == val]
        elif op == "!=":
            df = df[df[col] != val]
        elif op == "contains":
            df = df[df[col].astype(str).str.contains(str(val), na=False)]

    for t in config.get("transformations", []):
        ttype = t["type"]
        col = t.get("column")
        if ttype == "remove_dupes":
            df = df.drop_duplicates(subset=col if col else None)
        elif ttype in ("sort_asc", "sort_desc") and col and col in df.columns:
            df = df.sort_values(col, ascending=(ttype == "sort_asc"))
        elif col and col in df.columns:
            fn = TRANSFORMATIONS.get(ttype)
            if fn:
                try:
                    df[col] = fn(df, col)
                except Exception:
                    pass

    for c in config.get("add_columns", []):
        val = date.today().isoformat() if c["value"] == "today" else c["value"]
        df[c["name"]] = val

    output_path = Path(config["output_file"])
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_excel(str(output_path), index=False)

    return {
        "files_processed": 1,
        "records_extracted": len(df),
        "output": str(output_path),
    }
