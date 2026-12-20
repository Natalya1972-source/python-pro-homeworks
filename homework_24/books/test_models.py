from decimal import Decimal

import pytest


@pytest.mark.django_db
def test_create_category(category_factory):
    """Перевірка створення категорії."""

    category = category_factory(
        name="Програмування"
    )

    category.refresh_from_db()

    assert category.pk is not None
    assert category.name == "Програмування"


@pytest.mark.django_db
def test_create_book(book_factory):
    """Перевірка створення книги."""

    book = book_factory(
        title="Python для початківців",
        price=Decimal("750.00"),
        stock=5,
    )

    book.refresh_from_db()

    assert book.pk is not None
    assert book.title == "Python для початківців"
    assert book.price == Decimal("750.00")
    assert book.stock == 5
    assert book.category_id is not None


@pytest.mark.django_db
def test_book_without_stock(book_factory):
    """Перевірка збереження книги з нульовим залишком."""

    book = book_factory(stock=0)

    book.refresh_from_db()

    assert book.stock == 0
