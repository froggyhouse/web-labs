from fastapi import FastAPI, Depends, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import text
from pydantic import BaseModel, EmailStr
from app.database import get_db, Base, engine
from app.models import User

app = FastAPI(title="Lab 8 - Security API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://localhost", "http://localhost:8080"], 
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

class UserCreate(BaseModel):
    name: str
    email: EmailStr


@app.post("/users/safe")
def create_user_safe(user: UserCreate, db: Session = Depends(get_db)):
    db_user = User(name=user.name, email=user.email)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return {"status": "ok", "id": db_user.id}

@app.get("/users/safe")
def get_user_safe(email: str, db: Session = Depends(get_db)):
    result = db.execute(
        text("SELECT id, name, email FROM users WHERE email = :email"),
        {"email": email}
    ).fetchall()
    return {"users": [dict(r._mapping) for r in result]}

@app.get("/users/vulnerable")
def get_user_vulnerable(email: str, db: Session = Depends(get_db)):
    query = f"SELECT id, name, email FROM users WHERE email = '{email}'"
    result = db.execute(text(query)).fetchall()
    return {"users": [dict(r._mapping) for r in result], "executed_query": query}


@app.get("/admin")
def admin_panel(x_token: str = Header(None)):
    # Проверка токена в заголовке
    if x_token != "secret-admin-token":
        raise HTTPException(status_code=401, detail="Unauthorized")
    return {"message": "Admin access granted"}