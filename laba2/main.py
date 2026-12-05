from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, EmailStr, Field

app = FastAPI(
    title='User CRUD API',
    description='Лабораторная работа 2: REST API для CRUD операций над пользователями',
    version='1.0.0',
)


class UserCreate(BaseModel):
    name: str = Field(
        ..., min_length=2, max_length=50, description='Имя пользователя'
    )
    email: EmailStr = Field(..., description='Электронная почта')
    age: int = Field(..., ge=0, le=120, description='Возраст от 0 до 120')


class UserUpdate(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)
    email: EmailStr
    age: int = Field(..., ge=0, le=120)


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    age: int


fake_db: dict[int, dict] = {}
next_id = 1


@app.get(
    '/users',
    response_model=list[UserResponse],
    summary='Список всех пользователей',
)
def get_users():
    return list(fake_db.values())


@app.get(
    '/users/{user_id}',
    response_model=UserResponse,
    summary='Получить пользователя по ID',
)
def get_user(user_id: int):
    if user_id not in fake_db:
        raise HTTPException(status_code=404, detail='User not found')
    return fake_db[user_id]


@app.post(
    '/users',
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary='Создать пользователя',
)
def create_user(user: UserCreate):
    global next_id
    new_user = {
        'id': next_id,
        'name': user.name,
        'email': user.email,
        'age': user.age,
    }
    fake_db[next_id] = new_user
    next_id += 1
    return new_user


@app.put(
    '/users/{user_id}',
    response_model=UserResponse,
    summary='Полностью обновить пользователя',
)
def update_user(user_id: int, user: UserUpdate):
    if user_id not in fake_db:
        raise HTTPException(status_code=404, detail='User not found')
    updated_user = {
        'id': user_id,
        'name': user.name,
        'email': user.email,
        'age': user.age,
    }
    fake_db[user_id] = updated_user
    return updated_user


@app.delete(
    '/users/{user_id}',
    status_code=status.HTTP_204_NO_CONTENT,
    summary='Удалить пользователя',
)
def delete_user(user_id: int):
    if user_id not in fake_db:
        raise HTTPException(status_code=404, detail='User not found')
    del fake_db[user_id]
