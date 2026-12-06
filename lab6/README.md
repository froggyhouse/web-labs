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
```

![](screenshots/sZCp4sxS8IISUJHeCcU0b8LwJwDYqeO5QZdZb9FcctVZDqsb9M8IR6AT3uz60PEZYZcLFVt73vnzH7tHBURABfAQc4w7bg.jpg)
![](screenshots/W1WD6iBca9iGGd79cmFfyizM1TFbjY7Upv6tJKiAEgoBxmR9EuYi5xKAguSYqdiE05Ovl2Hob017-vLVMFMuxh47JI2gGA.jpg)
![](screenshots/YE8Gi9txdzTnpaCpspyIj7xLXCA1FysfvzeLLaozJctci3mrG9XUb3jeeMoyWjX4Ysac89z_zoSMFFbHUSInURRCF6hM8A.jpg)
![](screenshots/lmnqKnhmHOjzYnWHewRxmfGjuzeYiHw7pFYix2jAucKyGjjVAEtf6fFNv8dSMdEqS3U5qhplbdz1l7erNCWsl1lH.jpg)
![](screenshots/wvytzr1oUtV6E-jmAA7inmPx0EzCpA5-xg6UdvZ3XjJ3R2_TsVjUN49C9EGirPA5hPCp9NqaDa2Uj8cXwhW-YFJB.jpg)
![](screenshots/YQysKR0Wj-8BdPbbTQHutV7vOWUGlM6RozzSH-6mBRPd0kNrz4VlmF-bvzJt9I1N-ItQQeiJmpZrvKccC6cAAlA2CIy2dg.jpg)