from __future__ import annotations

import re
from pathlib import Path

import pandas as pd
import pdfplumber


def extract_tables_from_pdf(pdf_path: Path) -> list[dict]:
    records: list[dict] = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            tables = page.extract_tables() or []
            for table in tables:
                if not table or len(table) < 2:
                    continue
                headers = [
                    str(h).strip() if h else f"col_{i}"
                    for i, h in enumerate(table[0])
                ]
                for row in table[1:]:
                    if any(cell for cell in row):
                        record = {
                            headers[i]: (str(v).strip() if v else "")
                            for i, v in enumerate(row)
                            if i < len(headers)
                        }
                        records.append(record)
    return records


def extract_text_fields(pdf_path: Path, fields: dict) -> dict:
    result: dict = {}
    with pdfplumber.open(pdf_path) as pdf:
        text = "\n".join(page.extract_text() or "" for page in pdf.pages)
    for field_name, pattern in fields.items():
        match = re.search(pattern, text, re.IGNORECASE)
        result[field_name] = match.group(1).strip() if match else ""
    return result


def process(config: dict) -> dict:
    input_dir = Path(config["input_dir"])
    output_file = Path(config["output_file"])
    output_file.parent.mkdir(parents=True, exist_ok=True)

    pdf_files = sorted(input_dir.glob("*.pdf"))
    all_records: list[dict] = []

    for pdf_path in pdf_files:
        try:
            if config.get("extract_mode") == "fields":
                record = extract_text_fields(pdf_path, config.get("fields", {}))
                record["_archivo"] = pdf_path.name
                all_records.append(record)
            else:
                records = extract_tables_from_pdf(pdf_path)
                for r in records:
                    r["_archivo"] = pdf_path.name
                all_records.extend(records)
        except Exception as exc:
            all_records.append({"_archivo": pdf_path.name, "_error": str(exc)})

    if all_records:
        df = pd.DataFrame(all_records)
        df.to_excel(str(output_file), index=False)

    return {
        "files_processed": len(pdf_files),
        "records_extracted": len(all_records),
        "output": str(output_file),
    }
