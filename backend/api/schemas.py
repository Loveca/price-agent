from pydantic import BaseModel


class ScheduleConfig(BaseModel):
    mode: str = "interval"
    interval_minutes: int = 60
    fixed_times: list[str] = ["09:30", "12:00", "15:00"]
    enabled: bool = True


class TriggerResponse(BaseModel):
    status: str = "ok"
    count: int = 0
    message: str = ""
