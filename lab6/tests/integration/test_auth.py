def test_register_returns_201(client):
    r = client.post("/auth/register", json={
        "name": "Alice", "email": "alice@example.com", "age": 25, "password": "Secret123"
    })
    assert r.status_code == 201
    assert "password" not in r.json()

def test_login_returns_token(client):
    client.post("/auth/register", json={
        "name": "Alice", "email": "alice@example.com", "age": 25, "password": "Secret123"
    })
    r = client.post("/auth/login", data={"username": "alice@example.com", "password": "Secret123"})
    assert r.status_code == 200
    assert "access_token" in r.json()

def test_login_wrong_password(client):
    client.post("/auth/register", json={
        "name": "Alice", "email": "alice@example.com", "age": 25, "password": "Secret123"
    })
    r = client.post("/auth/login", data={"username": "alice@example.com", "password": "Wrong123"})
    assert r.status_code == 401

def test_protected_without_token(client):
    r = client.get("/users")
    assert r.status_code == 401

def test_protected_with_token(auth_client):
    r = auth_client.get("/users")
    assert r.status_code == 200

def test_me_returns_profile(auth_client):
    r = auth_client.get("/auth/me")
    assert r.status_code == 200
    assert r.json()["email"] == "alice@example.com"