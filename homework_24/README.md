## Домашнє завдання 24.1

### Тестування в Django та інтернаціоналізація

Проєкт: інтернет-магазин «Моя книжкова полиця».

### Реалізовано

- Інтернаціоналізацію українською та англійською мовами.
- Переклад моделей, форм, шаблонів і статусів.
- Файли перекладів django.po та django.mo.
- Три асинхронні views з асинхронними ORM-запитами.
- Unit-тести моделей, форм і представлень.
- Integration-тести користувацьких сценаріїв.
- Factory-boy для створення тестових даних.
- Mock для зовнішніх сервісів Stripe та email.
- Ізольоване тестове середовище.
- HTML-звіт про покриття коду.

### Асинхронні API

| API | Призначення |
|---|---|
| /api/books/<id>/availability/ | Наявність книги |
| /api/books/search/?q=Python | Пошук книг |
| /api/categories/<id>/availability/ | Статистика категорії |

Використано aget(), async for та aaggregate().

### Результати тестування

| Показник | Результат |
|---|---:|
| Загальна кількість тестів | 110 |
| Позначені unit-тести | 20 |
| Позначені integration-тести | 20 |
| Асинхронні views | 3 |
| Підтримувані мови | 2 |
| Необхідне покриття | 70% |
| Фактичне покриття | 83,86% |

### Запуск усіх тестів

```bash
docker compose -p homework_24 exec web python -m pytest -v
```

### Запуск unit-тестів

```bash
docker compose -p homework_24 exec web python -m pytest -m unit -v
```

### Запуск integration-тестів

```bash
docker compose -p homework_24 exec web python -m pytest -m integration -v
```

### Перевірка покриття

```bash
docker compose -p homework_24 exec web python -m pytest --cov-config=.coveragerc --cov --cov-report=term-missing --cov-report=html --cov-fail-under=70
```

HTML-звіт: htmlcov/index.html.

Міграції та тестові файли виключено
з розрахунку покриття.

Встановлена вимога щодо coverage виконана.