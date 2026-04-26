from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_status():
    response = client.get("/api/status")
    assert response.status_code == 200
    assert "api_ready" in response.json()

def test_extract_no_file():
    response = client.post("/api/extract")
    assert response.status_code == 422 # Unprocessable Entity due to missing file

def test_plan_no_doc():
    response = client.post("/api/plan", json={"document_id": "invalid", "num_days": 3, "focus_area": ""})
    assert response.status_code == 404
