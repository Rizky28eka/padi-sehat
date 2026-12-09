from fastapi.testclient import TestClient

from app.config import Settings
from app.main import app

client = TestClient(app)


def test_health_ok():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok", "service": "padi-sehat-api"}


def test_unknown_route_is_404():
    assert client.get("/tidak-ada").status_code == 404


def test_settings_have_no_default_secret():
    assert Settings(_env_file=None).secret_key == ""
