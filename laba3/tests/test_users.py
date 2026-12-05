import main
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def setup_function():
    main.fake_db.clear()
    main.next_id = 1


def valid_payload(**over):
    base = {
        'name': 'Alice',
        'email': 'alice@example.com',
        'age': 25,
        'password': 'Secret123',
    }
    base.update(over)
    return base


def test_create_ok():
    r = client.post('/users', json=valid_payload())
    assert r.status_code == 201
    body = r.json()
    assert body['id'] == 1
    assert 'password' not in body


def test_get_users_empty():
    assert client.get('/users').json() == []


def test_create_and_get():
    client.post('/users', json=valid_payload())
    r = client.get('/users/1')
    assert r.status_code == 200
    assert r.json()['name'] == 'Alice'


def test_update_user():
    client.post('/users', json=valid_payload())
    r = client.put(
        '/users/1',
        json={'name': 'Alice New', 'email': 'new@example.com', 'age': 26},
    )
    assert r.status_code == 200
    assert r.json()['name'] == 'Alice New'


def test_delete_ok():
    client.post('/users', json=valid_payload())
    assert client.delete('/users/1').status_code == 204
    assert client.get('/users/1').status_code == 404


def test_age_too_young():
    r = client.post('/users', json=valid_payload(age=17))
    assert r.status_code == 422
    assert r.json()['error']['code'] == 'validation_error'
    assert any(d['field'] == 'age' for d in r.json()['error']['details'])


def test_name_with_digits():
    r = client.post('/users', json=valid_payload(name='Alice123'))
    assert r.status_code == 422
    assert any('цифр' in d['message'] for d in r.json()['error']['details'])


def test_weak_password():
    r = client.post('/users', json=valid_payload(password='secret'))
    assert r.status_code == 422


def test_invalid_email():
    r = client.post('/users', json=valid_payload(email='not-an-email'))
    assert r.status_code == 422


def test_duplicate_email_conflict():
    assert client.post('/users', json=valid_payload()).status_code == 201
    r = client.post('/users', json=valid_payload(name='Bob'))
    assert r.status_code == 409
    assert r.json()['error']['code'] == 'conflict'


def test_not_found():
    r = client.get('/users/999')
    assert r.status_code == 404
    assert r.json()['error']['code'] == 'not_found'


def test_protected_admin_cannot_be_deleted():
    client.post('/users', json=valid_payload(email='admin@example.com'))
    r = client.delete('/users/1')
    assert r.status_code == 422
    assert r.json()['error']['code'] == 'business_rule_violation'


def test_max_users_limit(monkeypatch):
    monkeypatch.setattr(main, 'MAX_USERS', 1)
    assert client.post('/users', json=valid_payload()).status_code == 201
    r = client.post(
        '/users', json=valid_payload(email='bob@example.com', name='Bob')
    )
    assert r.status_code == 422
    assert r.json()['error']['code'] == 'business_rule_violation'
