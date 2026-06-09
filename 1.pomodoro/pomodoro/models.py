from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Session:
    id: str
    user_id: str
    type: str
    duration: int
    status: str
    created_at: datetime
    completed_at: Optional[datetime] = None


@dataclass
class TimerState:
    session_id: str
    time_remaining: int
    is_running: bool
