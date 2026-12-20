from decimal import Decimal

import pytest

from django.utils.translation import override

from books.forms import BookForm


pytestmark = pytest.mark.django_db


@pytest.fixture
def valid_book_data(category_factory):
    """Коректні дані для створення книги."""

    category = category_factory()

    return {
        "title": "Основи Python",
        "author": "Тестовий автор",
        "price": "750.00",
        "description": "Навчальна книга з Python",
        "stock": 10,
        "category": category.pk,
    }


def test_valid_book_form(valid_book_data):
    """Створення книги з коректними даними."""

    form = BookForm(data=valid_book_data)

    assert form.is_valid(), form.errors

    book = form.save()

    assert book.pk is not None
    assert book.title == "Основи Python"
    assert book.price == Decimal("750.00")
    assert book.stock == 10


@pytest.mark.parametrize(
    "price",
    ["0.00", "-100.00"],
)
@pytest.mark.parametrize(
    "language, expected_message",
    [
        (
            "uk",
            "Ціна повинна бути більшою за 0.",
        ),
        (
            "en",
            "Price must be greater than 0.",
        ),
    ],
)
def test_invalid_book_price(
    valid_book_data,
    price,
    language,
    expected_message,
):
    """Перевірка правильної валідації обома мовами."""

    valid_book_data["price"] = price

    with override(language):

        form = BookForm(data=valid_book_data)

        assert not form.is_valid()
        assert "price" in form.errors

        assert (
            expected_message
            in form.errors["price"]
        )


def test_missing_book_title(valid_book_data):
    """Назва книги є обов'язковою."""

    valid_book_data["title"] = ""

    form = BookForm(data=valid_book_data)

    assert not form.is_valid()
    assert "title" in form.errors


def test_invalid_price_format(valid_book_data):
    """Ціна повинна бути числом."""

    valid_book_data["price"] = "abc"

    form = BookForm(data=valid_book_data)

    assert not form.is_valid()
    assert "price" in form.errors


def test_negative_stock(valid_book_data):
    """Залишок книг не може бути від'ємним."""

    valid_book_data["stock"] = -5

    form = BookForm(data=valid_book_data)

    assert not form.is_valid()
    assert "stock" in form.errors


def test_invalid_category(valid_book_data):
    """Неіснуюча категорія не приймається."""

    valid_book_data["category"] = 999999

    form = BookForm(data=valid_book_data)

    assert not form.is_valid()
    assert "category" in form.errors
