from __future__ import annotations

import sys
from pathlib import Path


def get_base_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent.parent


def get_templates_dir() -> Path:
    base = get_base_dir()
    return base / "templates"


def get_flows_dir() -> Path:
    base = get_base_dir()
    return base / "examples" / "flows"


def get_examples_dir() -> Path:
    base = get_base_dir()
    return base / "examples"
