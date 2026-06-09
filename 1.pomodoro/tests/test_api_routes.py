from app import create_app


def test_start_timer_endpoint():
    app = create_app()
    client = app.test_client()

    response = client.post(
        "/api/timer/start",
        json={"user_id": "u1", "duration": 1500},
    )

    assert response.status_code == 201
    assert response.json["user_id"] == "u1"
