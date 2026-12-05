from unittest.mock import Mock
import pytest
from app.exceptions import ConflictError
from app.schemas.user import UserCreate
from app.services.user_service import UserService

def test_service_rejects_duplicate_email():
    repo = Mock()
    repo.count.return_value = 0
    repo.get_by_email.return_value = Mock(id=1)
    service = UserService(repo)
    data = UserCreate(name="Alice", email="alice@example.com", age=25, password="Secret123")
    with pytest.raises(ConflictError):
        service.create_user(data)
    repo.create.assert_not_called()