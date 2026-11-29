from decimal import Decimal

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from books.models import Book

from .services import Cart


def cart_detail(request):
    """Відображення кошика покупця."""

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
    """Додавання книги до кошика."""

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


@require_POST
def cart_remove(request, book_id):
    """Видалення книги з кошика."""

    cart = Cart(request)
    cart.remove(book_id)

    messages.success(
        request,
        "Книгу видалено з кошика.",
    )

    return redirect("cart:detail")


@require_POST
def cart_clear(request):
    """Повне очищення кошика."""

    cart = Cart(request)
    cart.clear()

    messages.success(
        request,
        "Кошик очищено.",
    )

    return redirect("cart:detail")