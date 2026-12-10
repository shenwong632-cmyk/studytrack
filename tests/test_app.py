import os, sys, tempfile
from datetime import date, timedelta
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import app as studytrack


@pytest.fixture
def client():
    fd, path = tempfile.mkstemp()
    studytrack.app.config.update(DATABASE=path, TESTING=True)
    with studytrack.app.test_client() as c:
        yield c
    os.close(fd)
    os.remove(path)


def test_add_and_list(client):
    r = client.post("/api/sessions", json={"subject": "Python", "minutes": 30})
    assert r.status_code == 201
    assert client.get("/api/sessions").get_json()[0]["subject"] == "Python"


@pytest.mark.parametrize("bad", [{}, {"subject": "x", "minutes": 0}, {"subject": "", "minutes": 5}, {"subject": "x", "minutes": "abc"}])
def test_validation(client, bad):
    assert client.post("/api/sessions", json=bad).status_code == 400


def test_delete(client):
    sid = client.post("/api/sessions", json={"subject": "Math", "minutes": 10}).get_json()["id"]
    assert client.delete(f"/api/sessions/{sid}").status_code == 204
    assert client.get("/api/sessions").get_json() == []


def test_stats_and_streak(client):
    for i in range(3):
        d = (date.today() - timedelta(days=i)).isoformat()
        client.post("/api/sessions", json={"subject": "Python", "minutes": 60, "day": d})
    s = client.get("/api/stats").get_json()
    assert s["total_minutes"] == 180 and s["streak"] == 3


def test_update(client):
    sid = client.post("/api/sessions", json={"subject": "Math", "minutes": 10}).get_json()["id"]
    r = client.put(f"/api/sessions/{sid}", json={"subject": "Physics", "minutes": 45})
    assert r.status_code == 200
    s = client.get("/api/sessions").get_json()[0]
    assert s["subject"] == "Physics" and s["minutes"] == 45


def test_update_not_found(client):
    r = client.put("/api/sessions/999", json={"subject": "X", "minutes": 5})
    assert r.status_code == 404


def test_update_validation(client):
    sid = client.post("/api/sessions", json={"subject": "Math", "minutes": 10}).get_json()["id"]
    assert client.put(f"/api/sessions/{sid}", json={"subject": "", "minutes": 5}).status_code == 400
