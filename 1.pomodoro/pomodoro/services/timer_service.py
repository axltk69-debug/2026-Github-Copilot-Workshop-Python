class TimerService:
    def __init__(self, repository):
        self.repository = repository

    def start_timer(self, user_id: str, duration: int) -> dict:
        return self.repository.create_session(user_id, duration)

    def pause_timer(self, session_id: str) -> dict:
        return self.repository.update_session(session_id, {"status": "paused"})

    def stop_timer(self, session_id: str) -> dict:
        return self.repository.update_session(session_id, {"status": "stopped"})
