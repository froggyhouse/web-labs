import logging
from app.config import settings
from app.core.security import hash_password, verify_password
from app.exceptions import BusinessRuleError, ConflictError, NotFoundError
from app.repositories.user_repository import UserRepository
from app.schemas.auth import UserRegister
from app.schemas.user import UserUpdate

logger = logging.getLogger("app.service")

class UserService:
    def __init__(self, repo: UserRepository): self.repo = repo

    def list_users(self): return self.repo.list()

    def get_user(self, user_id: int):
        user = self.repo.get(user_id)
        if not user: raise NotFoundError(f"Пользователь id={user_id} не найден", {"user_id": user_id})
        return user

    def get_user_by_email(self, email: str): return self.repo.get_by_email(email)

    def register(self, data: UserRegister):
        if self.repo.count() >= settings.max_users:
            raise BusinessRuleError(f"Лимит пользователей ({settings.max_users})")
        if self.repo.get_by_email(data.email):
            raise ConflictError(f"Email {data.email} занят", {"field": "email"})
        user = self.repo.create(data.name, data.email, data.age, hash_password(data.password))
        logger.info("Registered user id=%s email=%s", user.id, user.email)
        return user

    def create_user(self, data):
        """Алиас для register — используется роутером /users и старыми тестами."""
        return self.register(data)

    def authenticate(self, email: str, password: str):
        user = self.repo.get_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            return None
        return user

    def update_user(self, user_id: int, data: UserUpdate):
        user = self.get_user(user_id)
        existing = self.repo.get_by_email(data.email)
        if existing and existing.id != user_id:
            raise ConflictError(f"Email {data.email} занят")
        return self.repo.update(user, data.name, data.email, data.age)

    def delete_user(self, user_id: int):
        user = self.get_user(user_id)
        if user.email.lower() in settings.protected_emails_set:
            raise BusinessRuleError("Нельзя удалить защищённого пользователя")
        self.repo.delete(user)