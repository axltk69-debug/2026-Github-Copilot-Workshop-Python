from pomodoro.services.statistics_service import StatisticsService


def test_get_today_count(repository):
    service = StatisticsService(repository)
    repository.create_session("u1", 1500)
    repository.update_session("1", {"status": "completed"})
    assert service.get_today_count("u1") == 1
