import pytest

from pomodoro.repositories.session_repository import InMemorySessionRepository
from pomodoro.services.timer_service import TimerService


@pytest.fixture
def repository():
    return InMemorySessionRepository()


@pytest.fixture
def timer_service(repository):
    return TimerService(repository)
