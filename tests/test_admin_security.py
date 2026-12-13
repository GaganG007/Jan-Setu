from fastapi.testclient import TestClient
from app.main import app
from app.database import set_verification_status

client = TestClient(app)

def test_admin_dashboard_is_disabled_without_credentials(monkeypatch):
    monkeypatch.delenv("JANSETHU_ADMIN_USERNAME", raising=False)
    monkeypatch.delenv("JANSETHU_ADMIN_PASSWORD", raising=False)
    response = client.get("/admin")
    assert response.status_code == 503

def test_admin_api_requires_authentication(monkeypatch):
    monkeypatch.setenv("JANSETHU_ADMIN_USERNAME", "test-admin")
    monkeypatch.setenv("JANSETHU_ADMIN_PASSWORD", "a-long-test-password")
    response = client.get("/api/admin/schemes")
    assert response.status_code == 401

def test_admin_cannot_mark_scheme_verified_without_review_evidence():
    try:
        set_verification_status(
            scheme_id="farmer-pmfby",
            status="verified",
            actor="test-admin",
            reviewer_note="reviewed",
            evidence_url="https://example.gov.in"
        )
    except ValueError as error:
        assert "at least 20 characters" in str(error)
    else:
        raise AssertionError("A short review note must not verify a record")
