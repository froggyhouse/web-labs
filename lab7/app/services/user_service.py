import logging
from app.config import settings
from app.exceptions import BusinessRuleError, ConflictError, NotFoundError
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate, UserUpdate, UserUpdateWithVersion

logger = logging.getLogger("app.service")

class UserService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    def list_users(self):
        return self.repo.list_all()

    def list_with_posts_bad(self):
        return self.repo.list_with_posts_bad()

    def list_with_posts_good(self):
        return self.repo.list_with_posts_good()

    def get_user(self, user_id: int):
        user = self.repo.get(user_id)
        if not user:
            raise NotFoundError(f"Пользователь id={user_id} не найден", {"user_id": user_id})
        return user

    def create_user(self, data: UserCreate):
        if self.repo.count() >= settings.max_users:
            raise BusinessRuleError(f"Лимит пользователей ({settings.max_users})")
        if self.repo.get_by_email(data.email):
            raise ConflictError(f"Email {data.email} занят", {"field": "email"})
        user = self.repo.create(data.name, data.email, data.age)
        logger.info("Created user id=%s email=%s", user.id, user.email)
        return user

    def update_user(self, user_id: int, data: UserUpdate):
        user = self.get_user(user_id)
        existing = self.repo.get_by_email(data.email)
        if existing and existing.id != user_id:
            raise ConflictError(f"Email {data.email} занят")
        return self.repo.update(user, data.name, data.email, data.age)

    def update_user_with_version(self, user_id: int, data: UserUpdateWithVersion, expected_version: int):
        user = self.get_user(user_id)
        if user.version != expected_version:
            raise ConflictError(
                f"Конфликт версий: ожидалась {expected_version}, текущая {user.version}",
                {"expected": expected_version, "actual": user.version}
            )
        user.name = data.name
        user.email = data.email.lower()
        user.age = data.age
        user.version += 1
        self.repo.db.commit()
        self.repo.db.refresh(user)
        return user

    def delete_user(self, user_id: int):
        user = self.get_user(user_id)
        if user.email.lower() in settings.protected_emails_set:
            raise BusinessRuleError("Нельзя удалить защищённого пользователя")
        self.repo.delete(user)