import main
from fastapi.testclient import TestClient
from main import app, fake_db

client = TestClient(app)


def setup_function():
    fake_db.clear()
    main.next_id = 1


def test_create_user():
    response = client.post(
        '/users',
        json={'name': 'Alice', 'email': 'alice@example.com', 'age': 25},
    )
    assert response.status_code == 201
    data = response.json()
    assert data['name'] == 'Alice'
    assert data['id'] == 1


def test_get_users_empty():
    response = client.get('/users')
    assert response.status_code == 200
    assert response.json() == []


def test_get_user_not_found():
    response = client.get('/users/999')
    assert response.status_code == 404


def test_create_and_get():
    client.post(
        '/users', json={'name': 'Kate', 'email': 'kate@example.com', 'age': 52}
    )
    response = client.get('/users/1')
    assert response.status_code == 200
    assert response.json()['name'] == 'Kate'


def test_update_user():
    client.post(
        '/users',
        json={'name': 'Alice', 'email': 'alice@example.com', 'age': 25},
    )
    response = client.put(
        '/users/1',
        json={'name': 'Alice New', 'email': 'new@example.com', 'age': 26},
    )
    assert response.status_code == 200
    assert response.json()['name'] == 'Alice New'


def test_delete_user():
    client.post(
        '/users',
        json={'name': 'Alice', 'email': 'alice@example.com', 'age': 25},
    )
    response = client.delete('/users/1')
    assert response.status_code == 204
    assert client.get('/users/1').status_code == 404


def test_invalid_age():
    response = client.post(
        '/users', json={'name': 'Kate', 'email': 'kate@example.com', 'age': -5}
    )
    assert response.status_code == 422
