from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Optional

from sqlmodel import Field, Session, SQLModel, create_engine, select


class FlowRun(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    flow_name: str
    status: str
    started_at: datetime = Field(default_factory=datetime.now)
    finished_at: Optional[datetime] = None
    duration_seconds: Optional[float] = None
    files_processed: int = 0
    records_extracted: int = 0
    output_path: Optional[str] = None
    error_message: Optional[str] = None


class FlowDefinition(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    yaml_path: str
    description: str = ""
    last_run: Optional[datetime] = None
    total_runs: int = 0
    success_runs: int = 0


_engine = None


def get_db_path() -> Path:
    base = Path.home() / ".bizflow"
    base.mkdir(parents=True, exist_ok=True)
    return base / "bizflow.db"


def get_engine():
    global _engine
    if _engine is None:
        _engine = create_engine(f"sqlite:///{get_db_path()}", echo=False)
    return _engine


def init_db() -> None:
    SQLModel.metadata.create_all(get_engine())


def create_run(flow_name: str) -> FlowRun:
    init_db()
    run = FlowRun(flow_name=flow_name, status="running")
    with Session(get_engine()) as session:
        session.add(run)
        session.commit()
        session.refresh(run)
    return run


def update_run(
    run_id: int,
    status: str,
    duration: Optional[float] = None,
    files_processed: int = 0,
    records_extracted: int = 0,
    outputs: Optional[list] = None,
    errors: Optional[list] = None,
    **_: dict,
) -> Optional[FlowRun]:
    with Session(get_engine()) as session:
        run = session.get(FlowRun, run_id)
        if run is None:
            return None
        run.status = status
        run.finished_at = datetime.now()
        run.duration_seconds = duration
        run.files_processed = files_processed
        run.records_extracted = records_extracted
        if outputs:
            run.output_path = "\n".join(outputs)
        if errors:
            run.error_message = "\n".join(errors)
        session.add(run)
        session.commit()
        session.refresh(run)
        return run


def list_runs(limit: int = 20) -> list[FlowRun]:
    with Session(get_engine()) as session:
        stmt = select(FlowRun).order_by(FlowRun.started_at.desc()).limit(limit)
        return list(session.exec(stmt))


def get_run(run_id: int) -> Optional[FlowRun]:
    with Session(get_engine()) as session:
        return session.get(FlowRun, run_id)
