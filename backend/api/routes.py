from fastapi import APIRouter, HTTPException

from backend.api.schemas import ScheduleConfig, TriggerResponse
from backend.config import load_settings, save_settings
from backend.scheduler.scheduler import restart_scheduler, trigger_manual
from backend.storage.store import get_news, get_news_by_id, get_stats

router = APIRouter(prefix="/api")


@router.get("/news")
def api_news(date: str | None = None, page: int = 1, size: int = 20):
    return get_news(date, page, size)


@router.get("/news/{news_id}")
def api_news_detail(news_id: str):
    item = get_news_by_id(news_id)
    if not item:
        raise HTTPException(status_code=404, detail="News item not found")
    return item


@router.post("/trigger", response_model=TriggerResponse)
def api_trigger():
    try:
        results = trigger_manual()
        return TriggerResponse(status="ok", count=len(results), message=f"Found {len(results)} items")
    except Exception as e:
        return TriggerResponse(status="error", count=0, message=str(e))


@router.get("/schedule")
def api_get_schedule():
    settings = load_settings()
    return settings.get("schedule", {})


@router.put("/schedule")
def api_update_schedule(config: ScheduleConfig):
    settings = load_settings()
    settings["schedule"] = config.model_dump()
    save_settings(settings)
    restart_scheduler()
    return config


@router.get("/stats")
def api_stats():
    return get_stats()
