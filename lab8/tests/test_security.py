import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db

engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

def test_create_user():
    r = client.post("/users/safe", json={"name": "Alice", "email": "alice@example.com"})
    assert r.status_code == 200

def test_sql_injection_vulnerable():
    # Создаем жертву
    client.post("/users/safe", json={"name": "Alice", "email": "alice@example.com"})
    
    # Пытаемся взломать уязвимый эндпоинт
    r = client.get("/users/vulnerable?email=' OR '1'='1")
    assert r.status_code == 200
    # Инъекция сработала - видим всех пользователей
    assert len(r.json()["users"]) > 0

def test_sql_injection_safe():
    client.post("/users/safe", json={"name": "Alice", "email": "alice@example.com"})
    
    # Пытаемся взломать безопасный эндпоинт
    r = client.get("/users/safe?email=' OR '1'='1")
    assert r.status_code == 200
    # Инъекция НЕ сработала - пустой список
    assert len(r.json()["users"]) == 0

def test_auth_unauthorized():
    r = client.get("/admin")
    assert r.status_code == 401

def test_auth_authorized():
    r = client.get("/admin", headers={"x-token": "secret-admin-token"})
    assert r.status_code == 200