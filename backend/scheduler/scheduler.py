from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger

from backend.agent.graph import run_agent
from backend.config import load_settings

_scheduler: BackgroundScheduler | None = None


def _job():
    print("[Scheduler] Running agent...")
    try:
        results = run_agent()
        print(f"[Scheduler] Agent completed, {len(results)} items found")
    except Exception as e:
        print(f"[Scheduler] Agent error: {e}")


def start_scheduler():
    global _scheduler
    if _scheduler and _scheduler.running:
        return

    _scheduler = BackgroundScheduler()
    _apply_schedule()
    _scheduler.start()
    print("[Scheduler] Started")


def stop_scheduler():
    global _scheduler
    if _scheduler and _scheduler.running:
        _scheduler.shutdown(wait=False)
        print("[Scheduler] Stopped")
    _scheduler = None


def restart_scheduler():
    stop_scheduler()
    start_scheduler()


def _apply_schedule():
    """Apply schedule settings to the scheduler."""
    if not _scheduler:
        return

    _scheduler.remove_all_jobs()
    settings = load_settings()
    sched = settings.get("schedule", {})

    if not sched.get("enabled", True):
        return

    mode = sched.get("mode", "interval")

    if mode == "interval":
        minutes = sched.get("interval_minutes", 60)
        _scheduler.add_job(_job, IntervalTrigger(minutes=minutes), id="agent_job")
    elif mode == "fixed_times":
        for t in sched.get("fixed_times", []):
            parts = t.split(":")
            h, m = int(parts[0]), int(parts[1])
            _scheduler.add_job(
                _job, CronTrigger(hour=h, minute=m), id=f"agent_job_{h}_{m}"
            )


def trigger_manual() -> list[dict]:
    """Manually trigger the agent and return results."""
    return run_agent()
