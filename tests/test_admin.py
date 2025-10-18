from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_admin_requires_superuser():
    # Attempt to access admin endpoint without token
    resp = client.get("/api/admin/jobs")
    assert resp.status_code == 401 or resp.status_code == 403
