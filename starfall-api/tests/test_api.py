import json

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
SAMPLE = {
    "products": [{"id": "X", "type": "finished"}],
    "nodes": [{"id": "A", "type": "factory", "makes": {"X": {"capacity": 1}}},
              {"id": "B", "type": "customer"}],
    "lanes": [{"src": "A", "dst": "B", "product": "X", "lead_time": {"mean": 1}, "capacity": 5}],
}


def test_health_reports_versions():
    body = client.get("/health").json()
    assert body["status"] == "ok" and body["engine"]


def test_validate_accepts_good_network():
    assert client.post("/networks/validate", json=SAMPLE).status_code == 200


def test_validate_rejects_cycle():
    bad = json.loads(json.dumps(SAMPLE))
    bad["lanes"].append({"src": "B", "dst": "A", "product": "X", "lead_time": {"mean": 1}, "capacity": 5})
    r = client.post("/networks/validate", json=bad)
    assert r.status_code == 422 and "cycle" in str(r.json())


def test_scenario_hash_is_stable():
    scn = {"name": "s", "network": "n"}
    assert client.post("/scenarios", json=scn).json() == client.post("/scenarios", json=scn).json()
