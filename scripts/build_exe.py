from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
BUILD = ROOT / "build"
SPEC = ROOT / "BizFlow.spec"


def write_launcher() -> Path:
    launcher = ROOT / "bizflow_launcher.py"
    launcher.write_text(
        '''from __future__ import annotations

import os
import sys
import threading
import time
import webbrowser
from pathlib import Path


def _meipass() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent


def _ensure_user_workspace() -> Path:
    workspace = Path.home() / "BizFlow"
    (workspace / "output").mkdir(parents=True, exist_ok=True)
    (workspace / "facturas").mkdir(parents=True, exist_ok=True)
    return workspace


def _copy_examples(workspace: Path) -> None:
    src_examples = _meipass() / "examples"
    if not src_examples.exists():
        return
    import shutil as _shutil

    dst_examples = workspace / "examples"
    if not dst_examples.exists():
        _shutil.copytree(src_examples, dst_examples)


def main() -> None:
    workspace = _ensure_user_workspace()
    _copy_examples(workspace)
    os.chdir(workspace)
    os.environ.setdefault("BIZFLOW_FLOWS_DIR", str(workspace / "examples" / "flows"))

    if len(sys.argv) > 1:
        from bizflow.cli import app
        app()
        return

    print("\\n  BizFlow v1.0.0")
    print("  Workspace:", workspace)
    print("  Iniciando dashboard en http://127.0.0.1:8000 ...\\n")

    threading.Timer(1.5, lambda: webbrowser.open("http://127.0.0.1:8000")).start()

    import uvicorn
    try:
        uvicorn.run("bizflow.api:app", host="127.0.0.1", port=8000, log_level="warning")
    except KeyboardInterrupt:
        print("\\n  BizFlow detenido.")


if __name__ == "__main__":
    main()
''',
        encoding="utf-8",
    )
    return launcher


def write_spec(launcher: Path) -> Path:
    spec_content = f'''# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_submodules, collect_data_files

datas = [
    (r"{(ROOT / 'templates').as_posix()}", "templates"),
    (r"{(ROOT / 'examples').as_posix()}", "examples"),
]

hidden = []
hidden += collect_submodules("bizflow")
hidden += collect_submodules("pdfplumber")
hidden += collect_submodules("openpyxl")
hidden += collect_submodules("pandas")
hidden += collect_submodules("sqlmodel")
hidden += collect_submodules("apscheduler")
hidden += collect_submodules("fastapi")
hidden += collect_submodules("uvicorn")
hidden += collect_submodules("typer")
hidden += collect_submodules("rich")
hidden += collect_submodules("jinja2")
hidden += ["email.mime.multipart", "email.mime.text", "email.mime.base", "email.encoders"]

a = Analysis(
    [r"{launcher.as_posix()}"],
    pathex=[r"{ROOT.as_posix()}"],
    binaries=[],
    datas=datas,
    hiddenimports=hidden,
    hookspath=[],
    runtime_hooks=[],
    excludes=["tkinter", "matplotlib", "PyQt5", "PyQt6", "PySide6"],
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="BizFlow",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
'''
    SPEC.write_text(spec_content, encoding="utf-8")
    return SPEC


def main() -> None:
    print("==> Limpiando builds previos...")
    for p in (DIST, BUILD):
        if p.exists():
            shutil.rmtree(p, ignore_errors=True)

    launcher = write_launcher()
    write_spec(launcher)

    print("==> Empaquetando con PyInstaller...")
    result = subprocess.run(
        [sys.executable, "-m", "PyInstaller", "--clean", "--noconfirm", str(SPEC)],
        cwd=str(ROOT),
    )
    if result.returncode != 0:
        sys.exit(result.returncode)

    exe_path = DIST / ("BizFlow.exe" if sys.platform == "win32" else "BizFlow")
    if exe_path.exists():
        print(f"\n==> Listo. Ejecutable creado en: {exe_path}")
    else:
        print("\n==> PyInstaller termino, pero no se encontro el ejecutable esperado.")


if __name__ == "__main__":
    main()
