# Лабораторная работа 5 — Тестирование API
Углублённое тестирование REST API из лабораторной 4:
unit-тесты бизнес-логики с mock, integration-тесты HTTP-слоя, покрытие кода.

## Покрытые сценарии

- **Обычные**: создание, чтение, обновление, удаление.
- **Граничные**: возраст 18 и 120 (допустимые), 17 (недопустимый); имя из 2 символов (допустимо) и 1 (недопустимо).
- **Ошибочные**: дубль email (409), не найдено (404), защищённый admin (422), слабый пароль (422), невалидный email (422).




## Запуск
http://localhost:8000/docs
```bash
    docker compose up --build
```

Запуск тестов
```bash
    docker compose run --rm --build web pytest tests/ -v
```
![](screenshots/6qq3BYXcwCt3lmxMe_ZgklLQbKE-GwpLLnwOJqL8enQTNpA0PcNoT9DTcstiMg7P7P5p35iDrmd8MFFH45mvuwHSmvrkjw.jpg)