# Лабораторная работа 6 — Аутентификация и работа с БД
REST API с JWT-аутентификацией, профилем пользователя и миграциями Alembic.

## Аутентификация
- **Регистрация:** `POST /auth/register` (name, email, age, password).
- **Логин:** `POST /auth/login` (form-data: `username`=email, `password`) → JWT.
- **Профиль:** `GET /auth/me` (требует Bearer-токен).


## Защита эндпоинтов
Все `/users` эндпоинты требуют заголовок `Authorization: Bearer <token>`.
Без токена — `401 Unauthorized`. С невалидным — тоже `401`.

## Миграции БД
Alembic. Первая миграция создаёт таблицу `users` со всеми полями:
`id`, `name`, `email`, `age`, `hashed_password`, `is_active`, `created_at`.

```bash
docker compose run --rm web alembic upgrade head
docker compose run --rm web alembic current