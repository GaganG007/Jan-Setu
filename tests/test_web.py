from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_homepage_loads():
    response = client.get("/")
    assert response.status_code == 200
    assert "JanSetu" in response.text
    assert "Government services" in response.text
    assert 'rel="canonical"' in response.text


def test_public_pages_load():
    for path in (
        "/schemes", "/documents", "/search?q=scholarship",
        "/how-it-works", "/about", "/guides", "/contact", "/faq",
        "/privacy-policy", "/terms", "/disclaimer", "/accessibility",
    ):
        response = client.get(path)
        assert response.status_code == 200, path
        assert "JanSetu" in response.text, path


def test_detail_pages_only_expose_published_records():
    assert client.get("/scheme/not-a-real-record").status_code == 404
    assert client.get("/document/not-a-real-record").status_code == 404


def test_robots_and_sitemap():
    robots = client.get("/robots.txt")
    sitemap = client.get("/sitemap.xml")
    assert robots.status_code == 200
    assert "Sitemap:" in robots.text
    assert sitemap.status_code == 200
    assert "<urlset" in sitemap.text


def test_contact_honeypot_is_accepted_without_sending(monkeypatch):
    response = client.post("/api/contact", json={"website": "spam"})
    assert response.status_code == 200
    assert response.json()["ok"] is True


def test_contact_validation_rejects_invalid_email():
    response = client.post("/api/contact", json={
        "name": "Test User",
        "email": "not-an-email",
        "subject": "Question about JanSetu",
        "message": "A sufficiently long test message.",
    })
    assert response.status_code == 422


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_scheme_catalogue():
    response = client.get("/api/schemes")
    assert response.status_code == 200
    assert len(response.json()["schemes"]) >= 4


def test_profile_matching_endpoint():
    response = client.post("/api/match", json={"profile": {
        "age": 19,
        "state": "Karnataka",
        "occupation": "student",
        "education": "Undergraduate"
    }})
    assert response.status_code == 200
    assert response.json()["results"]
