from decimal import Decimal

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from books.models import Book

from .services import Cart


def cart_detail(request):
    """Відображає актуальні позиції кошика, кількість книг
    та загальну вартість покупок.
    """

    cart = Cart(request)
    items = cart.get_items()

    total_price = sum(
        (item["total_price"] for item in items),
        Decimal("0.00"),
    )

    return render(
        request,
        "cart/detail.html",
        {
            "cart_items": items,
            "total_quantity": sum(
                item["quantity"] for item in items
            ),
            "total_price": total_price,
        },
    )


@require_POST
def cart_add(request, book_id):
    """Додає книгу до кошика через POST-запит.

    Перевіряє кількість та доступний залишок,
    після чого перенаправляє покупця до кошика.
    """

    cart = Cart(request)
    book = get_object_or_404(Book, pk=book_id)

    try:
        quantity = int(request.POST.get("quantity", 1))

        cart.add(book, quantity)

        messages.success(
            request,
            f'Книгу "{book.title}" додано до кошика.',
        )

    except ValueError as error:
        messages.error(request, str(error))

    return redirect("cart:detail")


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


@require_POST
def cart_remove(request, book_id):
    """Видаляє вибрану книгу з кошика через POST-запит
    та перенаправляє покупця до кошика.
    """

    cart = Cart(request)
    cart.remove(book_id)

    messages.success(
        request,
        "Книгу видалено з кошика.",
    )

    return redirect("cart:detail")


@require_POST
def cart_clear(request):
    """Очищує всі позиції кошика через POST-запит
    та перенаправляє покупця до порожнього кошика.
    """

    cart = Cart(request)
    cart.clear()

    messages.success(
        request,
        "Кошик очищено.",
    )

    return redirect("cart:detail")
