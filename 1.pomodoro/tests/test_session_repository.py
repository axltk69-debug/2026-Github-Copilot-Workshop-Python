from pomodoro.repositories.session_repository import InMemorySessionRepository


def test_create_and_get_session():
    repo = InMemorySessionRepository()
    created = repo.create_session("u1", 1200)
    fetched = repo.get_session(created["id"])
    assert fetched["id"] == created["id"]
