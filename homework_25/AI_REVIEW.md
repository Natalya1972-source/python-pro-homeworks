# AI Code Review — Homework 25.1

## Проєкт «Моя книжкова полиця»

**Автор:** Наталія

**Інструменти AI:** ChatGPT, GitHub Copilot.

**Мета:** покращення продуктивності, надійності, безпеки та читабельності Django-проєкту.

Рекомендації AI проаналізовано та застосовано вибірково. Зміни перевірено за допомогою pytest.

## 1. Оптимізація BookStatsView

Файл: `books/views.py`.

### Оригінальний код

```python
class BookStatsView(
    LoginRequiredMixin,
    View,
):

    def get(
        self,
        request,
    ):

        logger.info(
            "Користувач %s відкрив статистику",
            request.user.username,
        )

        total_books = Book.objects.count()

        total_categories = (
            Category.objects.count()
        )

        total_stock = (
            Book.objects.aggregate(
                total=Sum("stock")
            )["total"]
            or 0
        )

        out_of_stock = (
            Book.objects.filter(
                stock=0
            ).count()
        )

        return render(
            request,
            "books/stats.html",
            {
                "total_books": total_books,
                "total_categories": total_categories,
                "total_stock": total_stock,
                "out_of_stock": out_of_stock,
            },
        )
```


### Виявлена проблема

Оригінальний код виконував чотири окремі ORM-запити
для отримання статистики книжкового магазину.

**Важливість:** середня.

### Рекомендації AI

- Об'єднати підрахунок книг, залишків та відсутніх
  книг за допомогою aggregate().
- Використати Count, Sum та Q.
- Зберегти перевірку авторизації.
- Додати docstrings і регресійні тести.

### Результат

Кількість запитів для статистики зменшено
з чотирьох до двох, тобто на 50%.
Правильність результату та кількість SQL-запитів
перевірено тестами.

Тести: `books/test_ai_review_views.py`.

### Фінальний код

```python
class BookStatsView(
    LoginRequiredMixin,
    View,
):
    """Відображає статистику магазину
    для авторизованого користувача.
    """

    def get(self, request):
        """Обчислює статистику за допомогою
        двох SQL-запитів та повертає HTML.
        """

        logger.info(
            "Користувач %s відкрив статистику",
            request.user.username,
        )

        # AI-assisted optimization:
        # об'єднуємо три агрегації в один запит.

        statistics = Book.objects.aggregate(
            total_books=Count("pk"),

            total_stock=Sum(
                "stock",
                default=0,
            ),

            out_of_stock=Count(
                "pk",
                filter=Q(stock=0),
            ),
        )

        total_categories = (
            Category.objects.count()
        )

        return render(
            request,
            "books/stats.html",
            {
                **statistics,
                "total_categories": total_categories,
            },
        )
```

## 2. Покращення cart_update

Файл: `cart/views.py`.

### Оригінальний код

```python
@require_POST
def cart_update(request, book_id):
    """Зміна кількості книг."""

    cart = Cart(request)
    book = get_object_or_404(Book, pk=book_id)

    try:
        quantity = int(request.POST.get("quantity", 1))

        if quantity < 0:
            raise ValueError(
                "Кількість не може бути від'ємною."
            )

        cart.update(book, quantity)

        messages.success(
            request,
            "Кошик оновлено.",
        )

    except ValueError as error:
        messages.error(request, str(error))

    return redirect("cart:detail")
```


### Виявлені проблеми

- Некоректні дані Django-сесії могли спричинити помилки.
- Видалені з бази книги залишалися в кошику.
- Від'ємна кількість у сервісі помилково видаляла книгу.
- Перевірка кількості була розподілена між view і сервісом.

**Важливість:** середня.

### Рекомендації AI

- Перевіряти структуру та значення даних сесії.
- Централізувати бізнес-правила в класі Cart.
- Відхиляти від'ємну кількість через ValueError.
- Видаляти позицію при нульовій кількості.
- Очищувати записи видалених книг.
- Додати тести для некоректних даних.

### Відхилені рекомендації

Не змінено механізм паралельного оновлення сесій,
оскільки він потребує окремого архітектурного рішення.

Збережено розрахунок підсумків у cart_detail(),
щоб не створювати зайвих SQL-запитів.

Книги з нульовим залишком не видаляються автоматично.

### Результат

Підвищено надійність кошика та централізовано
перевірку кількості. Наявні тести оформлення
замовлень продовжують проходити.

Тести: `cart/test_ai_review_cart.py`.

### Фінальний код

```python
@require_POST
def cart_update(request, book_id):
    """Оновлює кількість книг у кошику через POST-запит.

    Передає перевірку бізнес-правил сервісу Cart.
    Нульова кількість видаляє книгу з кошика.
    """

    cart = Cart(request)
    book = get_object_or_404(Book, pk=book_id)

    try:
        quantity = int(request.POST.get("quantity", 1))

        cart.update(book, quantity)

        messages.success(
            request,
            "Кошик оновлено.",
        )

    except ValueError as error:
        messages.error(request, str(error))

    return redirect("cart:detail")
```

### Сервіс Cart: оригінальний код

```python
class Cart:
    """Кошик покупця на основі Django sessions."""

    def __init__(self, request):
        self.session = request.session
        self.cart = self.session.get("cart", {})

    def save(self):
        """Збереження кошика в сесії."""
        self.session["cart"] = self.cart
        self.session.modified = True

    def add(self, book, quantity=1):
        """Додавання книги до кошика."""
        book_id = str(book.pk)

        if quantity < 1:
            raise ValueError("Кількість має бути більшою за нуль.")

        current_quantity = self.cart.get(book_id, 0)
        new_quantity = current_quantity + quantity

        if new_quantity > book.stock:
            raise ValueError("Недостатньо книг у наявності.")

        self.cart[book_id] = new_quantity
        self.save()

    def update(self, book, quantity):
        """Зміна кількості книг у кошику."""
        book_id = str(book.pk)

        if quantity <= 0:
            self.remove(book_id)
            return

        if quantity > book.stock:
            raise ValueError("Недостатньо книг у наявності.")

        self.cart[book_id] = quantity
        self.save()

    def remove(self, book_id):
        """Видалення книги з кошика."""
        book_id = str(book_id)

        if book_id in self.cart:
            del self.cart[book_id]
            self.save()

    def get_items(self):
        """Отримання книг і розрахунок вартості."""
        books = Book.objects.filter(
            id__in=self.cart.keys()
        ).select_related("category")

        items = []

        for book in books:
            quantity = self.cart[str(book.pk)]

            items.append({
                "book": book,
                "quantity": quantity,
                "price": book.price,
                "total_price": book.price * quantity,
            })

        return items

    def get_total_quantity(self):
        """Загальна кількість книг."""
        return sum(self.cart.values())

    def get_total_price(self):
        """Загальна вартість кошика."""
        return sum(
            (
                item["total_price"]
                for item in self.get_items()
            ),
            Decimal("0.00"),
        )

    def clear(self):
        """Очищення кошика."""
        self.cart = {}
        self.save()
```

### Сервіс Cart: фінальний код

```python
class Cart:
    """Кошик покупця на основі Django sessions."""

    def __init__(self, request):
        """Ініціалізує кошик та очищує некоректні дані сесії."""

        self.session = request.session
        raw_cart = self.session.get("cart", {})

        self.cart = {}

        if isinstance(raw_cart, dict):

            for book_id, quantity in raw_cart.items():

                # Перевіряємо ідентифікатор книги
                if (
                    not isinstance(book_id, str)
                    or not book_id.isascii()
                    or not book_id.isdigit()
                    or book_id.startswith("0")
                    or len(book_id) > 19
                    or int(book_id) > 2**63 - 1
                ):
                    continue

                # Перевіряємо кількість книг
                if (
                    type(quantity) is not int
                    or quantity <= 0
                    or quantity > 2**31 - 1
                ):
                    continue

                self.cart[book_id] = quantity

        # Зберігаємо виправлений стан сесії
        if self.cart != raw_cart:
            self.save()

    def save(self):
        """Зберігає поточний стан кошика в сесії."""

        self.session["cart"] = self.cart
        self.session.modified = True

    def add(self, book, quantity=1):
        """Додає книгу з перевіркою кількості та залишку."""

        book_id = str(book.pk)

        if type(quantity) is not int:
            raise ValueError(
                "Кількість має бути цілим числом."
            )

        if quantity < 1:
            raise ValueError(
                "Кількість має бути більшою за нуль."
            )

        current_quantity = self.cart.get(book_id, 0)
        new_quantity = current_quantity + quantity

        if new_quantity > book.stock:
            raise ValueError(
                "Недостатньо книг у наявності."
            )

        self.cart[book_id] = new_quantity
        self.save()

    def update(self, book, quantity):
        """Змінює кількість або видаляє книгу при нулі."""

        book_id = str(book.pk)

        if type(quantity) is not int:
            raise ValueError(
                "Кількість має бути цілим числом."
            )

        if quantity < 0:
            raise ValueError(
                "Кількість не може бути від'ємною."
            )

        if quantity == 0:
            self.remove(book_id)
            return

        if quantity > book.stock:
            raise ValueError(
                "Недостатньо книг у наявності."
            )

        self.cart[book_id] = quantity
        self.save()

    def remove(self, book_id):
        """Видаляє зазначену книгу з кошика."""

        book_id = str(book_id)

        if book_id in self.cart:
            del self.cart[book_id]
            self.save()

    def get_items(self):
        """Повертає актуальні позиції та очищує видалені книги."""

        books = Book.objects.filter(
            id__in=self.cart.keys()
        ).select_related("category")

        items = []
        existing_ids = set()

        for book in books:

            book_id = str(book.pk)
            existing_ids.add(book_id)

            quantity = self.cart[book_id]

            items.append({
                "book": book,
                "quantity": quantity,
                "price": book.price,
                "total_price": book.price * quantity,
            })

        # Видаляємо записи книг, яких більше немає в БД
        missing_ids = self.cart.keys() - existing_ids

        if missing_ids:

            for book_id in missing_ids:
                del self.cart[book_id]

            self.save()

        return items

    def get_total_quantity(self):
        """Обчислює кількість книг за актуальними позиціями."""

        return sum(
            item["quantity"]
            for item in self.get_items()
        )

    def get_total_price(self):
        """Обчислює загальну вартість актуальних позицій."""

        return sum(
            (
                item["total_price"]
                for item in self.get_items()
            ),
            Decimal("0.00"),
        )

    def clear(self):
        """Повністю очищує кошик покупця."""

        self.cart = {}
        self.save()
```

## 3. Покращення checkout_view

Файл: `payments/views.py`.

### Оригінальний код

```python
@login_required
@require_POST
def checkout_view(request, order_id):
    """Оплата замовлення покупця."""

    order = get_object_or_404(
        Order,
        pk=order_id,
        customer=request.user,
    )

    detail_url = reverse(
        "orders:detail",
        kwargs={"order_id": order.pk},
    )

    success_url = request.build_absolute_uri(
        detail_url + "?payment=success"
    )

    cancel_url = request.build_absolute_uri(
        detail_url + "?payment=cancel"
    )

    try:

        payment_url = start_checkout(
            order=order,
            success_url=success_url,
            cancel_url=cancel_url,
        )

        return redirect(payment_url)

    except ValueError as error:

        messages.warning(
            request,
            str(error),
        )

    except stripe.StripeError:

        logger.exception(
            "Помилка Stripe для замовлення №%s",
            order.pk,
        )

        messages.error(
            request,
            "Не вдалося підключитися до платіжної системи.",
        )

    return redirect(
        "orders:detail",
        order_id=order.pk,
    )
```


### Виявлена проблема

Обробник ValueError показував користувачу текст
будь-якого такого винятку. Це могло призвести
до розкриття технічної інформації.

**Важливість:** середня.

### Рекомендації AI

- Створити спеціальний виняток CheckoutError.
- Відокремити бізнес-помилки від технічних.
- Показувати загальні повідомлення при технічних помилках.
- Записувати технічні помилки в журнал.
- Зберегти перевірку авторизації та власника замовлення.
- Зберегти обмеження POST і тестового режиму Stripe.

### Результат

Покращено обробку помилок без зміни основної
логіки платіжної системи.
Наявні тести Stripe, demo-оплати та webhook
пройшли успішно.

Тести: `payments/test_ai_review_checkout.py`.

### Фінальний код

```python
@login_required
@require_POST
def checkout_view(request, order_id):
    """Ініціює тестову оплату замовлення через Stripe.

    Доступна лише авторизованому власнику замовлення
    за допомогою POST-запиту.

    У разі успіху перенаправляє покупця до Stripe Checkout,
    а при помилці повертає на сторінку замовлення.

    Очікувані бізнес-помилки показує користувачу,
    технічні помилки записує в журнал.
    """

    order = get_object_or_404(
        Order,
        pk=order_id,
        customer=request.user,
    )

    detail_url = reverse(
        "orders:detail",
        kwargs={"order_id": order.pk},
    )

    success_url = request.build_absolute_uri(
        detail_url + "?payment=success"
    )

    cancel_url = request.build_absolute_uri(
        detail_url + "?payment=cancel"
    )

    try:

        payment_url = start_checkout(
            order=order,
            success_url=success_url,
            cancel_url=cancel_url,
        )

        return redirect(payment_url)

    except CheckoutError as error:

        messages.warning(
            request,
            str(error),
        )

    except stripe.StripeError:

        logger.exception(
            "Помилка Stripe для замовлення №%s",
            order.pk,
        )

        messages.error(
            request,
            "Не вдалося підключитися до платіжної системи.",
        )

    except ValueError:

        logger.exception(
            "Неочікувана помилка оплати замовлення №%s",
            order.pk,
        )

        messages.error(
            request,
            "Не вдалося підготувати оплату замовлення.",
        )

    return redirect(
        "orders:detail",
        order_id=order.pk,
    )
```

### Новий виняток CheckoutError

```python
class CheckoutError(ValueError):
    """Очікувана помилка підготовки платіжної сесії."""
```

У create_payment_session() та start_checkout() десять очікуваних ValueError замінено на CheckoutError. Логіку validate_payment() залишено без змін.


## Загальний висновок

Використання ChatGPT та GitHub Copilot допомогло:

- оптимізувати SQL-запити;
- покращити валідацію даних;
- підвищити надійність кошика;
- покращити обробку помилок оплати;
- розширити автоматизоване тестування;
- покращити документацію коду.

Рекомендації AI не застосовувалися автоматично.
Їх перевірено, адаптовано до проєкту та протестовано.
