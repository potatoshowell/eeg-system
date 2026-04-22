def test_register(client):
    r = client.post("/auth/register", json={
        "username": "newuser", "email": "new@test.com", "password": "pass123"
    })
    assert r.status_code == 201
    assert r.json()["username"] == "newuser"


def test_register_duplicate(client, registered_user):
    r = client.post("/auth/register", json={
        "username": "testuser", "email": "other@test.com", "password": "pass"
    })
    assert r.status_code == 400


def test_login(client, registered_user):
    r = client.post("/auth/login", json=registered_user)
    assert r.status_code == 200
    assert "access_token" in r.json()


def test_login_wrong_password(client, registered_user):
    r = client.post("/auth/login", json={"username": "testuser", "password": "wrong"})
    assert r.status_code == 401


def test_get_me(client, auth_headers):
    r = client.get("/auth/me", headers=auth_headers)
    assert r.status_code == 200
    assert r.json()["username"] == "testuser"


def test_get_me_no_token(client):
    r = client.get("/auth/me")
    assert r.status_code == 401
