# Лабораторная работа 4 — Слоистая архитектура backend-приложения
REST API для управления пользователями, переписанный по слоям:
Handler → Service → Repository → ORM → БД.
Демонстрирует Dependency Injection, конфигурацию через переменные окружения
и работу с базой данных через SQLAlchemy ORM.


## Архитектура
HTTP (Handler) - `app/api/routes/users.py` - принять запрос, вызвать сервис, вернуть ответ с кодом 
DI - `app/api/deps.py` - собрать цепочку зависимостей через `Depends` 
Бизнес-логика (Service) - `app/services/user_service.py` - бизнес-правила, проверки, хэширование пароля 
Доступ к данным (Repository) - `app/repositories/user_repository.py` - CRUD через SQLAlchemy, никакой логики 
ORM-модель - `app/models/user.py` - таблица `users` 
Схемы (Pydantic) - `app/schemas/user.py` - валидация входа/выхода, контракт API 
Конфигурация - `app/config.py` переменные окружения через pydantic-settings 

**Поток запроса:** `HTTP → Handler → Service → Repository → БД` и обратно.

## База данных
- SQLAlchemy ORM, SQLite.
- Таблица создаётся автоматически при старте (`Base.metadata.create_all`).
  В реальном проекте здесь были бы миграции Alembic.
- Пароль хранится как `sha256`-хэш (`password_hash`), не в открытом виде.

## Запуск
http://localhost:8000/docs
```bash
    docker compose up --build
```

Запуск тестов
```bash
    docker compose run --rm --build web pytest tests/ -v
```
