from __future__ import annotations

import os
import time
from pathlib import Path
from typing import Optional

import typer
from dotenv import load_dotenv
from rich.console import Console

from bizflow import __version__
from bizflow.paths import get_flows_dir

load_dotenv()

app = typer.Typer(
    help="BizFlow — Automatizador de procesos de negocio",
    no_args_is_help=True,
    add_completion=False,
)
console = Console()


def _resolve_flows_dir(flows_dir: Optional[Path]) -> Path:
    if flows_dir is not None:
        return flows_dir
    env_dir = os.environ.get("BIZFLOW_FLOWS_DIR")
    if env_dir:
        return Path(env_dir)
    local = Path("./examples/flows")
    if local.exists():
        return local
    return get_flows_dir()


@app.command()
def run(
    flow_name: str = typer.Argument(..., help="Nombre del flow a ejecutar"),
    flows_dir: Optional[Path] = typer.Option(None, "--flows-dir", help="Directorio de flows YAML"),
):
    """Ejecuta un flow de automatización definido en YAML."""
    from bizflow.database import create_run, init_db, update_run
    from bizflow.engine import execute_step, load_flow
    from bizflow.tui import print_flow_result, print_header, run_with_progress

    init_db()
    print_header(flow_name, "Iniciando ejecución...")

    resolved_dir = _resolve_flows_dir(flows_dir)
    yaml_path = resolved_dir / f"{flow_name}.yaml"
    if not yaml_path.exists():
        console.print(f"[red]Flow no encontrado:[/] {yaml_path}")
        raise typer.Exit(1)

    flow = load_flow(yaml_path)
    run_record = create_run(flow_name)
    start = time.time()

    steps_with_progress = [
        (step.name, lambda s=step: execute_step(s)) for step in flow.steps
    ]

    results = run_with_progress(steps_with_progress)
    duration = time.time() - start

    merged = {
        "files_processed": sum(int(r.get("files_processed", 0) or 0) for r in results),
        "records_extracted": sum(int(r.get("records_extracted", 0) or 0) for r in results),
        "outputs": [r["output"] for r in results if r.get("output")],
        "errors": [r["error"] for r in results if r.get("error")],
    }
    status = "failed" if merged["errors"] else "success"
    update_run(
        run_record.id,
        status=status,
        duration=duration,
        files_processed=merged["files_processed"],
        records_extracted=merged["records_extracted"],
        outputs=merged["outputs"],
        errors=merged["errors"],
    )
    print_flow_result(flow_name, merged, duration)


@app.command("list")
def list_flows(
    flows_dir: Optional[Path] = typer.Option(None, "--flows-dir", help="Directorio de flows YAML"),
):
    """Lista todos los flows disponibles."""
    import yaml
    from rich import box
    from rich.table import Table

    from bizflow.tui import print_header

    print_header("Flows disponibles")
    resolved_dir = _resolve_flows_dir(flows_dir)
    table = Table(box=box.SIMPLE, header_style="bold white")
    table.add_column("Nombre", width=30)
    table.add_column("Descripción", ratio=1)
    table.add_column("Pasos", width=8, justify="right")

    files = sorted(resolved_dir.glob("*.yaml"))
    if not files:
        console.print(f"[yellow]No se encontraron flows en {resolved_dir}[/]")
        return

    for yaml_file in files:
        try:
            with open(yaml_file, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f) or {}
            table.add_row(
                yaml_file.stem,
                data.get("description", "—"),
                str(len(data.get("steps", []))),
            )
        except Exception as exc:
            table.add_row(yaml_file.stem, f"[red]error: {exc}[/]", "—")
    console.print(table)


@app.command()
def status(limit: int = typer.Option(20, help="Número de ejecuciones a mostrar")):
    """Muestra el historial de ejecuciones."""
    from bizflow.database import init_db, list_runs
    from bizflow.tui import print_header, print_runs_table

    init_db()
    print_header("Historial de ejecuciones")
    runs = list_runs(limit=limit)
    if not runs:
        console.print("[dim]No hay ejecuciones registradas aún.[/]")
        return
    print_runs_table(runs)


@app.command()
def web(
    host: str = typer.Option("127.0.0.1", help="Host del servidor"),
    port: int = typer.Option(8000, help="Puerto del servidor"),
    no_browser: bool = typer.Option(False, "--no-browser", help="No abrir browser"),
):
    """Inicia el dashboard web."""
    import threading
    import webbrowser

    import uvicorn

    from bizflow.tui import print_header

    print_header("Dashboard Web", f"http://{host}:{port}")
    if not no_browser:
        threading.Timer(1.2, lambda: webbrowser.open(f"http://{host}:{port}")).start()
    uvicorn.run("bizflow.api:app", host=host, port=port, reload=False, log_level="warning")


@app.command()
def version():
    """Muestra la versión de BizFlow."""
    console.print(f"[bold cyan]BizFlow[/] v{__version__}")


if __name__ == "__main__":
    app()
