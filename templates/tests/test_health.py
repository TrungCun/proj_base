"""Test mẫu: service khởi động được và trả lời đúng dạng."""


def test_health_returns_ok(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_response_keeps_caller_request_id(client):
    response = client.get("/health", headers={"X-Request-ID": "abc-123"})

    assert response.headers["X-Request-ID"] == "abc-123"


def test_unknown_path_returns_common_error_format(client):
    response = client.get("/khong-ton-tai", headers={"X-Request-ID": "abc-123"})

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "http_error"
    assert response.json()["error"]["request_id"] == "abc-123"
