import json
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from asgiref.sync import async_to_sync

from django.core.exceptions import ValidationError
from django.test import RequestFactory
from django.utils.translation import override

from books.async_views import (
    book_availability,
    book_search,
    category_availability,
)
from books.forms import BookForm
from books.models import Book, Category


pytestmark = pytest.mark.unit


# ======================================
# UNIT TESTS — MODELS
# ======================================

def test_category_string():

    category = Category(
        name="Програмування"
    )

    assert str(category) == "Програмування"


def test_book_string():

    book = Book(
        title="Python",
        author="Eric Matthes",
    )

    assert str(book) == "Python — Eric Matthes"


def test_book_default_stock():

    book = Book()

    assert book.stock == 0


# ======================================
# UNIT TESTS — FORMS
# ======================================

@pytest.mark.parametrize(
    "price, valid",
    [
        ("0.00", False),
        ("-0.01", False),
        ("0.01", True),
        ("750.00", True),
    ],
)
def test_clean_price(price, valid):

    form = BookForm()

    form.cleaned_data = {
        "price": Decimal(price),
    }

    if valid:

        assert form.clean_price() == Decimal(price)

    else:

        with pytest.raises(ValidationError):

            form.clean_price()


@pytest.mark.parametrize(
    "language, expected",
    [
        ("uk", "Введіть опис книги"),
        ("en", "Enter book description"),
    ],
)
def test_book_form_placeholder(
    language,
    expected,
):

    with override(language):

        form = BookForm()

        placeholder = (
            form.fields["description"]
            .widget.attrs["placeholder"]
        )

        assert str(placeholder) == expected


# ======================================
# UNIT TESTS — ASYNC VIEWS
# ======================================

@pytest.mark.parametrize(
    "stock, available",
    [
        (0, False),
        (3, True),
    ],
)
def test_availability_view(stock, available):

    book = Book(
        pk=1,
        title="Python",
        stock=stock,
    )

    request = RequestFactory().get("/")

    with patch.object(
        Book.objects,
        "aget",
        new_callable=AsyncMock,
        return_value=book,
    ) as mock_get:

        response = async_to_sync(
            book_availability
        )(request, pk=1)

    data = json.loads(response.content)

    assert response.status_code == 200
    assert data["stock"] == stock
    assert data["available"] is available

    mock_get.assert_awaited_once_with(pk=1)


def test_availability_missing_book():

    request = RequestFactory().get("/")

    with patch.object(
        Book.objects,
        "aget",
        new_callable=AsyncMock,
        side_effect=Book.DoesNotExist,
    ):

        response = async_to_sync(
            book_availability
        )(request, pk=999)

    assert response.status_code == 404


def test_availability_post_not_allowed():

    request = RequestFactory().post("/")

    with patch.object(
        Book.objects,
        "aget",
        new_callable=AsyncMock,
    ) as mock_get:

        response = async_to_sync(
            book_availability
        )(request, pk=1)

    assert response.status_code == 405

    mock_get.assert_not_awaited()


def test_category_statistics_view():

    category = Category(
        pk=1,
        name="Програмування",
    )

    queryset = MagicMock()

    queryset.aaggregate = AsyncMock(
        return_value={
            "total_books": 5,
            "available_books": 4,
            "total_stock": 20,
        }
    )

    request = RequestFactory().get("/")

    with (
        patch.object(
            Category.objects,
            "aget",
            new_callable=AsyncMock,
            return_value=category,
        ) as mock_category,

        patch.object(
            Book.objects,
            "filter",
            return_value=queryset,
        ) as mock_filter,
    ):

        response = async_to_sync(
            category_availability
        )(request, pk=1)

    data = json.loads(response.content)

    assert response.status_code == 200
    assert data["total_books"] == 5
    assert data["available_books"] == 4
    assert data["total_stock"] == 20

    mock_category.assert_awaited_once_with(pk=1)

    mock_filter.assert_called_once_with(
        category_id=1,
    )

    queryset.aaggregate.assert_awaited_once()


def test_book_search_view():

    book = Book(
        pk=1,
        title="Python",
        author="Eric Matthes",
        price=Decimal("500.00"),
        stock=3,
    )

    queryset = MagicMock()

    queryset.filter.return_value = queryset

    queryset.order_by.return_value = queryset

    queryset.__getitem__.return_value = queryset

    queryset.__aiter__.return_value = [book]

    request = RequestFactory().get(
        "/",
        {"q": "Python"},
    )

    with patch.object(
        Book.objects,
        "all",
        return_value=queryset,
    ):

        response = async_to_sync(
            book_search
        )(request)

    data = json.loads(response.content)

    assert response.status_code == 200
    assert data["query"] == "Python"
    assert data["count"] == 1

    assert (
        data["results"][0]["title"]
        == "Python"
    )

    queryset.filter.assert_called_once()
