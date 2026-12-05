from unittest.mock import Mock
import pytest

from app.config import settings
from app.exceptions import BusinessRuleError, ConflictError, NotFoundError
from app.schemas.user import UserCreate, UserUpdate
from app.services.user_service import UserService


@pytest.fixture
def mock_repo():
    return Mock()


@pytest.fixture
def service(mock_repo):
    return UserService(mock_repo)


def make_user_create(**over):
    base = {"name": "Alice", "email": "alice@example.com", "age": 25, "password": "Secret123"}
    base.update(over)
    return UserCreate(**base)


def test_create_user_success(service, mock_repo):
    mock_repo.count.return_value = 0
    mock_repo.get_by_email.return_value = None
    mock_repo.create.return_value = Mock(id=1, name="Alice", email="alice@example.com", age=25)

    user = service.create_user(make_user_create())

    assert user.id == 1
    mock_repo.create.assert_called_once()
    call_args = mock_repo.create.call_args
    assert call_args[0][3] != "Secret123"  


def test_create_user_rejects_when_limit_reached(service, mock_repo):
    mock_repo.count.return_value = settings.max_users

    with pytest.raises(BusinessRuleError) as exc_info:
        service.create_user(make_user_create())

    assert exc_info.value.code == "business_rule_violation"
    mock_repo.create.assert_not_called()  



def test_create_user_rejects_duplicate_email(service, mock_repo):
    mock_repo.count.return_value = 0
    mock_repo.get_by_email.return_value = Mock(id=1)  

    with pytest.raises(ConflictError) as exc_info:
        service.create_user(make_user_create())

    assert exc_info.value.code == "conflict"
    mock_repo.create.assert_not_called()


def test_get_user_not_found(service, mock_repo):
    mock_repo.get.return_value = None

    with pytest.raises(NotFoundError):
        service.get_user(999)


def test_update_user_rejects_email_taken_by_other(service, mock_repo):
    mock_repo.get.return_value = Mock(id=1, email="old@example.com")
    mock_repo.get_by_email.return_value = Mock(id=2)  

    with pytest.raises(ConflictError):
        service.update_user(1, UserUpdate(name="New", email="taken@example.com", age=30))


def test_delete_user_rejects_protected(service, mock_repo):
    mock_repo.get.return_value = Mock(id=1, email="admin@example.com")

    with pytest.raises(BusinessRuleError) as exc_info:
        service.delete_user(1)

    assert exc_info.value.code == "business_rule_violation"
    mock_repo.delete.assert_not_called()


def test_delete_user_success(service, mock_repo):
    mock_repo.get.return_value = Mock(id=1, email="alice@example.com")

    service.delete_user(1)

    mock_repo.delete.assert_called_once()