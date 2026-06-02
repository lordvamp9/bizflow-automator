from __future__ import annotations

import sys
from typing import Callable

from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.progress import (
    BarColumn,
    Progress,
    SpinnerColumn,
    TextColumn,
    TimeElapsedColumn,
)
from rich.table import Table
from rich.text import Text


def _build_console() -> Console:
    if sys.platform == "win32":
        try:
            sys.stdout.reconfigure(encoding="utf-8")
            sys.stderr.reconfigure(encoding="utf-8")
        except Exception:
            pass
    return Console(legacy_windows=False, force_terminal=True)


console = _build_console()


def print_header(title: str, subtitle: str = "") -> None:
    console.print()
    console.print(
        Panel(
            Text(f"BizFlow  —  {title}", justify="center", style="bold white"),
            subtitle=subtitle,
            style="blue",
            padding=(0, 2),
        )
    )
    console.print()


def print_flow_result(flow_name: str, result: dict, duration: float) -> None:
    table = Table(box=box.ROUNDED, show_header=False, padding=(0, 1))
    table.add_column(style="dim", width=22)
    table.add_column(style="white")
    table.add_row("Flow", flow_name)
    table.add_row("Archivos procesados", str(result.get("files_processed", 0)))
    table.add_row("Registros extraídos", str(result.get("records_extracted", 0)))
    table.add_row("Duración", f"{duration:.1f}s")
    table.add_row("Outputs", "\n".join(result.get("outputs", [])) or "—")
    if result.get("errors"):
        table.add_row("Errores", "\n".join(result["errors"]))

    style = "green" if not result.get("errors") else "yellow"
    title = "[bold green]✓ Flow completado[/]" if not result.get("errors") else "[bold yellow]⚠ Flow con avisos[/]"
    console.print(Panel(table, title=title, border_style=style))


def print_runs_table(runs: list) -> None:
    table = Table(box=box.SIMPLE, show_header=True, header_style="bold white")
    table.add_column("ID", width=5)
    table.add_column("Flow", width=25)
    table.add_column("Estado", width=10)
    table.add_column("Inicio", width=20)
    table.add_column("Duración", width=10)
    table.add_column("Archivos", width=10, justify="right")
    table.add_column("Registros", width=10, justify="right")

    for run in runs:
        status_style = {
            "success": "green",
            "failed": "red",
            "running": "yellow",
        }.get(run.status, "white")
        table.add_row(
            str(run.id),
            run.flow_name,
            Text(run.status, style=status_style),
            run.started_at.strftime("%Y-%m-%d %H:%M") if run.started_at else "—",
            f"{run.duration_seconds:.1f}s" if run.duration_seconds else "—",
            str(run.files_processed),
            str(run.records_extracted),
        )
    console.print(
        Panel(table, title="[bold white]Historial de ejecuciones[/]", border_style="dim")
    )


def run_with_progress(steps: list[tuple[str, Callable]]) -> list:
    results = []
    with Progress(
        SpinnerColumn(),
        TextColumn("[bold white]{task.description}"),
        BarColumn(bar_width=28),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        TimeElapsedColumn(),
        console=console,
    ) as progress:
        main = progress.add_task("Ejecutando flow...", total=len(steps))
        for step_name, step_fn in steps:
            task = progress.add_task(f"[cyan]{step_name}[/]", total=100)
            progress.update(task, advance=30)
            result = step_fn()
            progress.update(task, completed=100)
            progress.advance(main)
            results.append(result)
            ok = "[green]✓[/]" if not result.get("error") else "[red]✗[/]"
            console.print(f"  {ok} {step_name}")
    return results
