"""Pruebas de la ruta de estado."""


def test_health_reports_champion(client):
    response = client.get("/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["model"]["alias"].startswith("champion-")
