"""FND-01: health endpoint."""


def test_health_returns_ok(client):
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "app": "WebSentinel", "version": "0.1.0"}
