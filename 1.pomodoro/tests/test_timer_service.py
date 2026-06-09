def test_start_timer_creates_session(timer_service):
    session = timer_service.start_timer("u1", 1500)
    assert session["user_id"] == "u1"
    assert session["duration"] == 1500


def test_pause_timer_updates_status(timer_service):
    session = timer_service.start_timer("u1", 1500)
    updated = timer_service.pause_timer(session["id"])
    assert updated["status"] == "paused"
