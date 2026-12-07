def test_health_ok(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok", "db": "ok"}


def test_unknown_route_returns_json_error(client):
    res = client.get("/api/gibt-es-nicht")
    assert res.status_code == 404
    assert "error" in res.json()
