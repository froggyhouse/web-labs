from unittest.mock import Mock
import pytest
from app.exceptions import ConflictError, BusinessRuleError
from app.schemas.auth import UserRegister
from app.services.user_service import UserService

def make_data(**over):
    base = {"name": "Alice", "email": "alice@example.com", "age": 25, "password": "Secret123"}
    base.update(over)
    return UserRegister(**base)

def test_register_success():
    repo = Mock()
    repo.count.return_value = 0
    repo.get_by_email.return_value = None
    repo.create.return_value = Mock(id=1, name="Alice", email="alice@example.com", age=25)
    service = UserService(repo)
    user = service.register(make_data())
    assert user.id == 1
    repo.create.assert_called_once()

def test_register_rejects_duplicate_email():
    repo = Mock()
    repo.count.return_value = 0
    repo.get_by_email.return_value = Mock(id=1)
    service = UserService(repo)
    with pytest.raises(ConflictError):
        service.register(make_data())
    repo.create.assert_not_called()

def test_register_rejects_when_limit_reached():
    repo = Mock()
    repo.count.return_value = 100
    service = UserService(repo)
    with pytest.raises(BusinessRuleError):
        service.register(make_data())