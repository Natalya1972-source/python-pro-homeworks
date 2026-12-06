from decimal import Decimal

from django.db import transaction

from books.models import Book

from .emails import send_order_email
from .models import Order, OrderItem


@transaction.atomic
def create_order(customer, cart):
    """Створення замовлення з кошика покупця."""

    if not cart.cart:
        raise ValueError(
            "Ваш кошик порожній."
        )

    # Отримуємо книги та блокуємо їх
    # до завершення транзакції.

    books = {
        str(book.pk): book
        for book in Book.objects.select_for_update()
        .filter(pk__in=cart.cart.keys())
        .order_by("pk")
    }

    total_price = Decimal("0.00")

    # Перевіряємо наявність книг.

    for book_id, quantity in cart.cart.items():

        book = books.get(book_id)

        if book is None:
            raise ValueError(
                "Одна з книг більше недоступна."
            )

        if quantity <= 0:
            raise ValueError(
                "Некоректна кількість книг."
            )

        if book.stock < quantity:
            raise ValueError(
                f'Недостатньо книг "{book.title}" '
                f"у наявності. Залишок: "
                f"{book.stock} шт."
            )

        total_price += book.price * quantity

    # Створюємо замовлення.

    order = Order.objects.create(
        customer=customer,
        status=Order.Status.PENDING,
        total_price=total_price,
    )

    # Створюємо позиції замовлення.

    for book_id, quantity in cart.cart.items():

        book = books[book_id]

        OrderItem.objects.create(
            order=order,
            book=book,
            quantity=quantity,
            price=book.price,
        )

        # Зменшуємо залишок книг на складі.

        book.stock -= quantity

        book.save(update_fields=["stock"])

    # Очищаємо кошик після завершення транзакції.

    transaction.on_commit(cart.clear)

    # Відправляємо email після успішного
    # збереження замовлення в базі даних.

    transaction.on_commit(
        lambda: send_order_email(order),
        robust=True,
    )

    return order
