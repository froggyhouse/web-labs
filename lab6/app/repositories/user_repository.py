from typing import Optional
from sqlalchemy.orm import Session
from app.models.user import User

class UserRepository:
    def __init__(self, db: Session): self.db = db
    def list(self) -> list[User]: return self.db.query(User).all()
    def get(self, user_id: int) -> Optional[User]: return self.db.get(User, user_id)
    def get_by_email(self, email: str) -> Optional[User]:
        return self.db.query(User).filter(User.email == email.lower()).first()
    def count(self) -> int: return self.db.query(User).count()
    def create(self, name, email, age, hashed_password) -> User:
        user = User(name=name, email=email.lower(), age=age, hashed_password=hashed_password)
        self.db.add(user); self.db.commit(); self.db.refresh(user); return user
    def update(self, user, name, email, age) -> User:
        user.name = name; user.email = email.lower(); user.age = age
        self.db.commit(); self.db.refresh(user); return user
    def delete(self, user) -> None:
        self.db.delete(user); self.db.commit()