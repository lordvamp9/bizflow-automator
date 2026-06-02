from __future__ import annotations

from pathlib import Path
from typing import Optional

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from bizflow.engine import load_flow, run_flow

_scheduler: Optional[BackgroundScheduler] = None


def get_scheduler() -> BackgroundScheduler:
    global _scheduler
    if _scheduler is None:
        _scheduler = BackgroundScheduler()
        _scheduler.start()
    return _scheduler


def schedule_flow(yaml_path: Path, cron_expression: str, job_id: Optional[str] = None) -> str:
    flow = load_flow(yaml_path)
    job_id = job_id or f"flow_{flow.name}"
    trigger = CronTrigger.from_crontab(cron_expression)

    scheduler = get_scheduler()
    scheduler.add_job(
        run_flow,
        trigger=trigger,
        args=[flow, None],
        id=job_id,
        replace_existing=True,
    )
    return job_id


def list_jobs() -> list[dict]:
    scheduler = get_scheduler()
    return [
        {
            "id": job.id,
            "next_run": job.next_run_time.isoformat() if job.next_run_time else None,
            "trigger": str(job.trigger),
        }
        for job in scheduler.get_jobs()
    ]


def remove_job(job_id: str) -> bool:
    scheduler = get_scheduler()
    try:
        scheduler.remove_job(job_id)
        return True
    except Exception:
        return False
