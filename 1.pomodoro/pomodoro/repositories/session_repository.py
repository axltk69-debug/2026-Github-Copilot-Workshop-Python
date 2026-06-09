from datetime import datetime

from pomodoro.repositories.base import SessionRepository


class InMemorySessionRepository(SessionRepository):
    def __init__(self):
        self.sessions: dict[str, dict] = {}

    def create_session(self, user_id: str, duration: int) -> dict:
        session_id = str(len(self.sessions) + 1)
        session = {
            "id": session_id,
            "user_id": user_id,
            "type": "work",
            "duration": duration,
            "status": "running",
            "created_at": datetime.utcnow().isoformat(),
            "completed_at": None,
        }
        self.sessions[session_id] = session
        return session

    def get_session(self, session_id: str) -> dict:
        return self.sessions.get(session_id, {})

    def update_session(self, session_id: str, data: dict) -> dict:
        session = self.sessions.get(session_id)
        if not session:
            return {}
        session.update(data)
        if data.get("status") == "completed":
            session["completed_at"] = datetime.utcnow().isoformat()
        return session

    def get_user_sessions(self, user_id: str, today: bool = False) -> list[dict]:
        sessions = [s for s in self.sessions.values() if s["user_id"] == user_id]
        if not today:
            return sessions

        today_date = datetime.utcnow().date()
        return [
            s
            for s in sessions
            if datetime.fromisoformat(s["created_at"]).date() == today_date
        ]
