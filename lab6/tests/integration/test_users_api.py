from tests.conftest import valid_payload

def test_create_user_returns_201_and_hides_password(auth_client):
    r = auth_client.post("/users", json=valid_payload(email="bob@example.com"))
    assert r.status_code == 201
    assert "password" not in r.json()

def test_get_users_returns_list(auth_client):
    auth_client.post("/users", json=valid_payload(email="bob@example.com"))
    r = auth_client.get("/users")
    assert r.status_code == 200

def test_update_user_success(auth_client):
    auth_client.post("/users", json=valid_payload(email="bob@example.com"))
    r = auth_client.put("/users/2", json={"name": "Bob New", "email": "new@example.com", "age": 26})
    assert r.status_code == 200

def test_delete_user_returns_204(auth_client):
    auth_client.post("/users", json=valid_payload(email="bob@example.com"))
    assert auth_client.delete("/users/2").status_code == 204

def test_duplicate_email_returns_409(auth_client):
    auth_client.post("/users", json=valid_payload(email="bob@example.com"))
    r = auth_client.post("/users", json=valid_payload(email="bob@example.com", name="Bobby"))
    assert r.status_code == 409

def test_not_found(auth_client):
    r = auth_client.get("/users/999")
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "not_found"