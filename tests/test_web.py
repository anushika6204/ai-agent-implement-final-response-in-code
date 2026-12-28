from implement_final_response_in_code.web import app


def test_health_endpoint():
    response = app.test_client().get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_homepage_serves_dashboard():
    response = app.test_client().get("/")
    assert response.status_code == 200
    assert b"Verified Response Studio" in response.data


def test_demo_endpoint_returns_verified_response():
    response = app.test_client().get("/api/demo")
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "complete"
    assert data["evidence_ids"]
    assert "generated_message" not in data


def test_render_endpoint_rejects_non_object_json():
    response = app.test_client().post("/api/render", json=["not", "an", "object"])
    assert response.status_code == 400
    assert response.get_json()["error"] == "invalid_json_object"
