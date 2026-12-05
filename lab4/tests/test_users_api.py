from tests.conftest import valid_payload

def test_create_ok(client):
    r = client.post("/users", json=valid_payload())
    assert r.status_code == 201
    assert "password" not in r.json()

def test_age_too_young(client):
    assert client.post("/users", json=valid_payload(age=17)).status_code == 422

def test_weak_password(client):
    assert client.post("/users", json=valid_payload(password="secret")).status_code == 422

def test_duplicate_email_conflict(client):
    client.post("/users", json=valid_payload())
    r = client.post("/users", json=valid_payload(name="Bob"))
    assert r.status_code == 409

def test_not_found(client):
    assert client.get("/users/999").status_code == 404

def test_protected_admin(client):
    client.post("/users", json=valid_payload(email="admin@example.com"))
    assert client.delete("/users/1").status_code == 422

def test_delete_ok(client):
    client.post("/users", json=valid_payload())
    assert client.delete("/users/1").status_code == 204
    assert client.get("/users/1").status_code == 404

def test_update_ok(client):
    client.post("/users", json=valid_payload())
    r = client.put("/users/1", json={"name": "Alice New", "email": "new@example.com", "age": 26})
    assert r.status_code == 200