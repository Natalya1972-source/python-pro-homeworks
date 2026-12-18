# Домашнє завдання №23

## Асинхронність у Django

### Проєкт «Моя книжкова полиця»

Навчальний інтернет-магазин книг, створений
у межах курсу Python Pro.

Проєкт є продовженням домашніх завдань
попередніх занять.

## Реалізований функціонал

### Основні можливості

- Реєстрація та авторизація користувачів.
- Каталог книг.
- Категорії, пошук та пагінація.
- Обкладинки книг.
- Кошик покупця.
- Створення замовлень.
- Контроль залишків книг.
- Тестова оплата через Stripe.
- Навчальна симуляція оплати.
- Українська та англійська мови.

### Новий функціонал уроку №23

#### 1. Async Views

Реалізовано асинхронну перевірку
наявності книги в базі даних.

Використовуються:

- async def;
- await;
- асинхронний Django ORM;
- JsonResponse.

API перевірки наявності:

```text
GET /api/books/<id>/availability/
```

Сторінка книги автоматично оновлює інформацію
про залишки кожні 10 секунд через JavaScript Fetch.

#### 2. ASGI та Daphne

Проєкт налаштовано для роботи через ASGI.

Daphne забезпечує обробку HTTP-запитів
та WebSocket-з'єднань.

#### 3. Celery

Реалізовано фонову відправку електронних
листів після створення замовлення.

Celery Worker працює в окремому
Docker-контейнері.

Завдання передаються до Celery після
успішного завершення транзакції.

#### 4. Redis

Redis використовується для:

- кешування;
- черги завдань Celery;
- збереження результатів Celery;
- обміну повідомленнями Django Channels.

Розподіл логічних баз Redis:

| База | Призначення |
|------|-------------|
| DB 1 | Django Cache |
| DB 2 | Celery Broker |
| DB 3 | Celery Result Backend |
| DB 4 | Django Channels |

Для Channels налаштовано окремі тайм-аути
підключення та читання Redis.

#### 5. Django Channels та WebSockets

Реалізовано живе оновлення статусу
замовлення покупця.

WebSocket-маршрут:

```text
/ws/orders/<order_id>/
```

Особливості:

- авторизація користувача;
- перевірка власника замовлення;
- окрема група для кожного замовлення;
- отримання поточного статусу;
- оновлення статусу без перезавантаження;
- автоматичне відновлення з'єднання.

#### 6. Django Signals

Використовується сигнал post_save.

Після збереження замовлення через save()
та успішного завершення транзакції
надсилається повідомлення через Redis.

#### 7. Sync та Async

Використовуються адаптери:

- database_sync_to_async;
- async_to_sync.

Транзакційна логіка оформлення замовлення
залишається синхронною.

## Технології

- Python
- Django
- PostgreSQL
- Redis
- Celery
- Django Channels
- Daphne
- WebSockets
- Docker
- Docker Compose
- JavaScript
- HTML
- CSS
- Stripe Test Mode

## Структура проєкту

```text
homework_23/
├── accounts/
├── book_store/
│   ├── asgi.py
│   ├── celery.py
│   ├── settings.py
│   └── urls.py
├── books/
│   ├── models.py
│   ├── views.py
│   ├── async_views.py
│   ├── urls.py
│   └── test_async_views.py
├── cart/
├── orders/
│   ├── models.py
│   ├── services.py
│   ├── emails.py
│   ├── tasks.py
│   ├── consumers.py
│   ├── routing.py
│   ├── signals.py
│   ├── test_checkout.py
│   └── test_websocket.py
├── payments/
├── locale/
├── templates/
├── Dockerfile
├── compose.yaml
├── requirements.txt
├── .env.example
└── manage.py
```

## Запуск проєкту

Створити файл .env на основі .env.example
та встановити необхідні змінні середовища.

Запустити Docker-контейнери:

```bash
docker compose up -d --build
```

Перевірити стан контейнерів:

```bash
docker compose ps
```

Перевірити Django:

```bash
docker compose exec web python manage.py check
```

Сайт:

http://localhost:8000/

Адміністративна панель:

http://localhost:8000/admin/

## Запуск тестів

```bash
docker compose exec web python manage.py test accounts.tests books.tests books.test_async_views cart.tests orders.tests orders.test_checkout orders.test_websocket payments.tests -v 2
```

Перевіряються:

- оформлення замовлень;
- транзакції;
- контроль залишків;
- електронні листи;
- тестові платежі;
- асинхронні HTTP-запити;
- WebSocket-з'єднання;
- захист чужих замовлень;
- живе оновлення статусів.

## Особливості навчального проєкту

Платежі реалізовано в тестовому режимі.

Електронні листи виводяться в консоль Celery.

Статус замовлення оновлюється через WebSocket.
Статус оплати окремо через WebSocket
не транслюється.

Перевірка залишків книги через Fetch
реалізована періодичними HTTP-запитами.

## Автор

Наталія

Курс Python Pro

Домашнє завдання №23
