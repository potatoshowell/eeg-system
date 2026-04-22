def test_create_session(client, auth_headers):
    r = client.post("/eeg/sessions", headers=auth_headers, json={
        "title": "Test sesja",
        "analysis_type": "focus",
        "duration_seconds": 60,
        "classification_result": "focused",
        "confidence_score": 0.85,
    })
    assert r.status_code == 201
    assert r.json()["title"] == "Test sesja"


def test_list_sessions(client, auth_headers):
    client.post("/eeg/sessions", headers=auth_headers, json={
        "title": "Sesja 1", "analysis_type": "focus"
    })
    r = client.get("/eeg/sessions", headers=auth_headers)
    assert r.status_code == 200
    assert r.json()["total"] == 1


def test_filter_by_type(client, auth_headers):
    client.post("/eeg/sessions", headers=auth_headers, json={"title": "A", "analysis_type": "focus"})
    client.post("/eeg/sessions", headers=auth_headers, json={"title": "B", "analysis_type": "relaxation"})
    r = client.get("/eeg/sessions?analysis_type=focus", headers=auth_headers)
    assert r.json()["total"] == 1


def test_delete_session(client, auth_headers):
    r = client.post("/eeg/sessions", headers=auth_headers, json={"title": "Del", "analysis_type": "focus"})
    sid = r.json()["id"]
    r2 = client.delete(f"/eeg/sessions/{sid}", headers=auth_headers)
    assert r2.status_code == 204


def test_export_csv(client, auth_headers):
    client.post("/eeg/sessions", headers=auth_headers, json={"title": "Export", "analysis_type": "focus"})
    r = client.get("/eeg/export/csv", headers=auth_headers)
    assert r.status_code == 200
    assert "text/csv" in r.headers["content-type"]


def test_no_access_other_user(client, auth_headers):
    client.post("/auth/register", json={"username": "u2", "email": "u2@t.com", "password": "pass"})
    r2 = client.post("/auth/login", json={"username": "u2", "password": "pass"})
    h2 = {"Authorization": f"Bearer {r2.json()['access_token']}"}
    r = client.post("/eeg/sessions", headers=h2, json={"title": "U2 sesja", "analysis_type": "focus"})
    sid = r.json()["id"]
    r3 = client.get(f"/eeg/sessions/{sid}", headers=auth_headers)
    assert r3.status_code == 404
