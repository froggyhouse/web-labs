from tests.conftest import valid_payload


def test_create_user_returns_201_and_hides_password(client):
    r = client.post("/users", json=valid_payload())
    assert r.status_code == 201
    body = r.json()
    assert body["id"] == 1
    assert "password" not in body


def test_get_users_returns_list(client):
    client.post("/users", json=valid_payload())
    r = client.get("/users")
    assert r.status_code == 200
    assert len(r.json()) == 1


def test_update_user_success(client):
    client.post("/users", json=valid_payload())
    r = client.put("/users/1", json={"name": "Alice New", "email": "new@example.com", "age": 26})
    assert r.status_code == 200
    assert r.json()["name"] == "Alice New"


def test_delete_user_returns_204(client):
    client.post("/users", json=valid_payload())
    assert client.delete("/users/1").status_code == 204
    assert client.get("/users/1").status_code == 404


def test_age_boundary_18(client):
    r = client.post("/users", json=valid_payload(age=18))
    assert r.status_code == 201  


def test_age_boundary_120(client):
    r = client.post("/users", json=valid_payload(age=120))
    assert r.status_code == 201  


def test_age_below_boundary_17(client):
    r = client.post("/users", json=valid_payload(age=17))
    assert r.status_code == 422


def test_name_min_length_2(client):
    r = client.post("/users", json=valid_payload(name="Al"))
    assert r.status_code == 201


def test_name_too_short_1(client):
    r = client.post("/users", json=valid_payload(name="A"))
    assert r.status_code == 422


def test_duplicate_email_returns_409(client):
    client.post("/users", json=valid_payload())
    r = client.post("/users", json=valid_payload(name="Bob"))
    assert r.status_code == 409
    assert r.json()["error"]["code"] == "conflict"


def test_get_nonexistent_user_returns_404(client):
    r = client.get("/users/999")
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "not_found"


def test_delete_protected_admin_returns_422(client):
    client.post("/users", json=valid_payload(email="admin@example.com"))
    r = client.delete("/users/1")
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "business_rule_violation"


def test_invalid_email_returns_422(client):
    r = client.post("/users", json=valid_payload(email="not-an-email"))
    assert r.status_code == 422


def test_weak_password_returns_422(client):
    r = client.post("/users", json=valid_payload(password="secret"))
    assert r.status_code == 422