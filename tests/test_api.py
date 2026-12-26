"""The service answers, with the model that train.py has just written."""

from fastapi.testclient import TestClient

from api import app

client = TestClient(app)


def test_a_flat_gets_a_price():
    answer = client.get("/price", params={"code_commune": "69383", "surface": 60, "pieces": 3})
    assert answer.status_code == 200
    assert 500 < answer.json()["prix_m2"] < 20_000


def test_the_version_is_known():
    assert client.get("/version").json() == {"version": "local"}
