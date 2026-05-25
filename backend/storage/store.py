import json
import uuid
from datetime import datetime, date
from pathlib import Path

from backend.config import NEWS_DIR


def _date_file(d: date | None = None) -> Path:
    target = d or date.today()
    NEWS_DIR.mkdir(parents=True, exist_ok=True)
    return NEWS_DIR / f"{target.isoformat()}.json"


def _read_day(d: date | None = None) -> list[dict]:
    f = _date_file(d)
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    return []


def _write_day(d: date | None, news: list[dict]):
    f = _date_file(d)
    f.write_text(json.dumps(news, ensure_ascii=False, indent=2), encoding="utf-8")


def _dedup_key(item: dict) -> str:
    return item.get("url") or f"{item.get('source', '')}:{item.get('title', '')}"


def save_news(items: list[dict]) -> list[dict]:
    """Save new news items to today's file and return the newly persisted items."""
    existing = _read_day()
    existing_keys = {_dedup_key(n) for n in existing}
    saved: list[dict] = []

    for item in items:
        key = _dedup_key(item)
        if key in existing_keys:
            continue
        item.setdefault("id", str(uuid.uuid4()))
        item.setdefault("crawled_at", datetime.now().isoformat())
        existing.append(item)
        existing_keys.add(key)
        saved.append(item)

    _write_day(None, existing)
    return saved


def get_news(date_str: str | None = None, page: int = 1, size: int = 20) -> dict:
    """Paginated news query."""
    d = date.fromisoformat(date_str) if date_str else None
    all_news = _read_day(d)
    total = len(all_news)
    start = (page - 1) * size
    items = all_news[start : start + size]
    return {"total": total, "page": page, "size": size, "items": items}


def get_news_by_id(news_id: str) -> dict | None:
    """Find a news item by id across all dates."""
    if not NEWS_DIR.exists():
        return None
    for f in sorted(NEWS_DIR.glob("*.json"), reverse=True):
        news = json.loads(f.read_text(encoding="utf-8"))
        for item in news:
            if item.get("id") == news_id:
                return item
    return None


def get_stats() -> dict:
    """Today's statistics."""
    today = _read_day()
    price_increase = [n for n in today if n.get("commodity")]
    return {
        "date": date.today().isoformat(),
        "total_news": len(today),
        "price_increase_news": len(price_increase),
    }
