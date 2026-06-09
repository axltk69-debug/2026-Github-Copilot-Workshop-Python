from abc import ABC, abstractmethod


class SessionRepository(ABC):
    @abstractmethod
    def create_session(self, user_id: str, duration: int) -> dict:
        raise NotImplementedError

    @abstractmethod
    def get_session(self, session_id: str) -> dict:
        raise NotImplementedError

    @abstractmethod
    def update_session(self, session_id: str, data: dict) -> dict:
        raise NotImplementedError

    @abstractmethod
    def get_user_sessions(self, user_id: str, today: bool = False) -> list[dict]:
        raise NotImplementedError
