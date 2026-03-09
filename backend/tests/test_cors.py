from fastapi.testclient import TestClient

from app.main import app


def test_cors_headers_present():
    """Verify CORS middleware allows frontend origin."""
    client = TestClient(app, raise_server_exceptions=False)

    # Test preflight request
    response = client.options(
        "/api/jobs/test-job",
        headers={
            "Origin": "http://127.0.0.1:3000",
            "Access-Control-Request-Method": "DELETE",
        },
    )
    assert response.status_code == 200
    assert "access-control-allow-origin" in response.headers
    assert response.headers["access-control-allow-origin"] == "http://127.0.0.1:3000"


def test_cors_allows_frontend_methods():
    """Verify CORS allows POST, DELETE, etc. from frontend."""
    client = TestClient(app)

    response = client.options(
        "/api/jobs",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "POST",
        },
    )
    assert response.status_code == 200
    assert "access-control-allow-methods" in response.headers
    assert "POST" in response.headers["access-control-allow-methods"]
