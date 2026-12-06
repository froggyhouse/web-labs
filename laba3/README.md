# Лабораторная работа 3 — Валидация и обработка ошибок
REST API для User с валидацией полей, бизнес-правилами и структурированными ошибками. Расширение лабораторной 2.

Валидация:
- name: 2–50 символов, только буквы/пробел/дефис, без цифр
- email: формат email
- age: 18–120
- password: 8+ символов, заглавная + строчная + цифра (в ответе не возвращается)

Бизнес-правила:
- Email уникален (409 при дубле)
- Лимит 100 пользователей (422 при превышении)
- admin@example.com нельзя удалить (422)

![](screenshots/4s52YhLXHjuGfDX7_rIwEpQkJ-XOUKdjjLH_QuVAsV2Oz1rc8HEHlWlbyyJ01WuLPKLr0gNGHsa3qJ96hWldh_y4ratADw.jpg)
![](screenshots/XNOmLc1a8_IOBJQpMjYf2H_9ZyCXW0MMiQM37EMC6y1Zpa0SQxGpinIWLJ2Jhy6LaXjBQLr8LD_2HdkaJD-iidGq.jpg)
