class StatisticsService:
    def __init__(self, repository):
        self.repository = repository

    def get_today_count(self, user_id: str) -> int:
        sessions = self.repository.get_user_sessions(user_id, today=True)
        return len([s for s in sessions if s.get("status") == "completed"])
