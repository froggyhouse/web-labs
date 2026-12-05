import logging
import re

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr, Field, field_validator

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
)
logger = logging.getLogger('app')

app = FastAPI(
    title='User CRUD API',
    description='Лабораторная 3: валидация, бизнес-правила, обработка ошибок',
    version='2.0.0',
)


class UserCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)
    email: EmailStr = Field(...)
    age: int = Field(..., ge=18, le=120, description='Возраст 18–120')
    password: str = Field(..., min_length=8, max_length=72)

    @field_validator('name')
    @classmethod
    def name_valid(cls, v: str) -> str:
        v = v.strip()
        if re.search(r'\d', v):
            raise ValueError('Имя не должно содержать цифр')
        if not re.fullmatch(r'[A-Za-zА-Яа-яЁё\s\-]+', v):
            raise ValueError(
                'Имя может содержать только буквы, пробелы и дефис'
            )
        return v

    @field_validator('password')
    @classmethod
    def password_strong(cls, v: str) -> str:
        if not re.search(r'[A-Z]', v):
            raise ValueError('Пароль должен содержать заглавную букву')
        if not re.search(r'[a-z]', v):
            raise ValueError('Пароль должен содержать строчную букву')
        if not re.search(r'\d', v):
            raise ValueError('Пароль должен содержать цифру')
        return v


class UserUpdate(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)
    email: EmailStr
    age: int = Field(..., ge=18, le=120)

    @field_validator('name')
    @classmethod
    def name_valid(cls, v: str) -> str:
        v = v.strip()
        if re.search(r'\d', v):
            raise ValueError('Имя не должно содержать цифр')
        return v


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    age: int


fake_db: dict[int, dict] = {}
next_id = 1
MAX_USERS = 100
PROTECTED_EMAILS = {'admin@example.com'}


@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc: RequestValidationError):
    errors = []
    for err in exc.errors():
        field = '.'.join(str(p) for p in err['loc'] if p != 'body') or 'body'
        errors.append(
            {
                'field': field,
                'message': err['msg'],
                'type': err['type'],
            }
        )
    logger.warning(
        'Validation | %s %s | %s', request.method, request.url.path, errors
    )
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            'error': {
                'code': 'validation_error',
                'message': 'Ошибка валидации данных',
                'details': errors,
            }
        },
    )


@app.exception_handler(HTTPException)
async def http_handler(request: Request, exc: HTTPException):
    detail = (
        exc.detail
        if isinstance(exc.detail, dict)
        else {'message': str(exc.detail)}
    )
    code = detail.get('code', 'http_error')
    message = detail.get('message', detail.get('detail', 'Ошибка'))
    details = detail.get('details', {})
    logger.warning(
        'HTTP error | %s %s | code=%s message=%s',
        request.method,
        request.url.path,
        code,
        message,
    )
    return JSONResponse(
        status_code=exc.status_code,
        content={
            'error': {'code': code, 'message': message, 'details': details}
        },
    )


@app.exception_handler(Exception)
async def unhandled_handler(request: Request, exc: Exception):
    logger.exception('Unhandled | %s %s', request.method, request.url.path)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            'error': {
                'code': 'internal_error',
                'message': 'Внутренняя ошибка сервера',
                'details': {},
            }
        },
    )


@app.get('/users', response_model=list[UserResponse])
def get_users():
    return list(fake_db.values())


@app.get('/users/{user_id}', response_model=UserResponse)
def get_user(user_id: int):
    if user_id not in fake_db:
        raise HTTPException(
            status_code=404,
            detail={
                'code': 'not_found',
                'message': f'Пользователь id={user_id} не найден',
                'details': {'user_id': user_id},
            },
        )
    return fake_db[user_id]


@app.post('/users', response_model=UserResponse, status_code=201)
def create_user(user: UserCreate):
    global next_id
    if len(fake_db) >= MAX_USERS:
        raise HTTPException(
            status_code=422,
            detail={
                'code': 'business_rule_violation',
                'message': f'Достигнут лимит пользователей ({MAX_USERS})',
                'details': {'limit': MAX_USERS},
            },
        )
    if any(u['email'].lower() == user.email.lower() for u in fake_db.values()):
        raise HTTPException(
            status_code=409,
            detail={
                'code': 'conflict',
                'message': f'Email {user.email} уже занят',
                'details': {'field': 'email', 'value': user.email},
            },
        )
    new_user = {
        'id': next_id,
        'name': user.name,
        'email': user.email,
        'age': user.age,
    }
    fake_db[next_id] = new_user
    next_id += 1
    logger.info(
        'Created user id=%s email=%s', new_user['id'], new_user['email']
    )
    return new_user


@app.put('/users/{user_id}', response_model=UserResponse)
def update_user(user_id: int, user: UserUpdate):
    if user_id not in fake_db:
        raise HTTPException(
            status_code=404,
            detail={
                'code': 'not_found',
                'message': f'Пользователь id={user_id} не найден',
                'details': {'user_id': user_id},
            },
        )
    if any(
        u['id'] != user_id and u['email'].lower() == user.email.lower()
        for u in fake_db.values()
    ):
        raise HTTPException(
            status_code=409,
            detail={
                'code': 'conflict',
                'message': f'Email {user.email} уже занят',
                'details': {'field': 'email', 'value': user.email},
            },
        )
    fake_db[user_id] = {
        'id': user_id,
        'name': user.name,
        'email': user.email,
        'age': user.age,
    }
    return fake_db[user_id]


@app.delete('/users/{user_id}', status_code=204)
def delete_user(user_id: int):
    if user_id not in fake_db:
        raise HTTPException(
            status_code=404,
            detail={
                'code': 'not_found',
                'message': f'Пользователь id={user_id} не найден',
                'details': {'user_id': user_id},
            },
        )
    if fake_db[user_id]['email'].lower() in PROTECTED_EMAILS:
        raise HTTPException(
            status_code=422,
            detail={
                'code': 'business_rule_violation',
                'message': 'Этого пользователя нельзя удалить',
                'details': {
                    'user_id': user_id,
                    'email': fake_db[user_id]['email'],
                },
            },
        )
    del fake_db[user_id]
