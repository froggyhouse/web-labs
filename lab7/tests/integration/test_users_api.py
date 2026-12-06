from tests.conftest import valid_payload

def test_create_user(client):
    r = client.post("/users", json=valid_payload())
    assert r.status_code == 201


def test_n_plus_1_blocked(client):
    r = client.post("/users", json=valid_payload())
    assert r.status_code == 201

    r = client.get("/users/demo/n-plus-1")
    assert r.status_code == 500

def test_optimized_works(client):
    client.post("/users", json=valid_payload())
    r = client.get("/users/demo/optimized")
    assert r.status_code == 200
    assert len(r.json()) == 1

def test_optimistic_lock_conflict(client):
    r = client.post("/users", json=valid_payload())
    assert r.status_code == 201
    user_id = r.json()["id"]
    version = r.json()["version"]

    r = client.put(f"/users/{user_id}/optimistic", json={
        "name": "Alice New", "email": "alice@example.com", "age": 26, "version": version
    })
    assert r.status_code == 200
    assert r.json()["version"] == version + 1

    r = client.put(f"/users/{user_id}/optimistic", json={
        "name": "Alice Again", "email": "alice@example.com", "age": 27, "version": version
    })
    assert r.status_code == 409