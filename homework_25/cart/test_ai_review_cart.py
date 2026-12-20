from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from django.contrib.sessions.backends.db import SessionStore

from cart.services import Cart
from cart.views import cart_update


pytestmark = pytest.mark.django_db


def make_cart(raw_cart):
    """Створює кошик із заданим станом сесії."""

    session = SessionStore()
    session["cart"] = raw_cart
    session.save()

    return Cart(
        SimpleNamespace(session=session)
    )


@pytest.mark.parametrize(
    "raw_cart",
    ["broken", [], None],
)
def test_invalid_cart_session(raw_cart):
    # Generated with AI, reviewed and modified

    cart = make_cart(raw_cart)

    assert cart.cart == {}
    assert cart.session["cart"] == {}
    assert cart.get_items() == []
    assert cart.get_total_quantity() == 0


@pytest.mark.parametrize(
    "quantity",
    ["two", -1, 0, True, 1.5, None],
)
def test_invalid_session_quantity(
    book_factory,
    quantity,
):
    # Generated with AI, reviewed and modified

    book = book_factory()

    cart = make_cart({
        str(book.pk): quantity,
    })

    assert cart.cart == {}
    assert cart.get_items() == []


def test_invalid_book_id():
    # Generated with AI, reviewed and modified

    cart = make_cart({
        "invalid": 2,
        "0": 3,
        "-1": 1,
    })

    assert cart.cart == {}
    assert cart.get_total_quantity() == 0


def test_deleted_book_removed_from_cart(book_factory):
    # Generated with AI, reviewed and modified

    book = book_factory()

    cart = make_cart({
        str(book.pk): 3,
    })

    book.delete()

    assert cart.get_total_quantity() == 0
    assert cart.get_items() == []
    assert cart.cart == {}
    assert cart.session["cart"] == {}


def test_negative_quantity_rejected(book_factory):
    # Generated with AI, reviewed and modified

    book = book_factory(stock=10)

    cart = make_cart({
        str(book.pk): 2,
    })

    with pytest.raises(ValueError):
        cart.update(book, -1)

    assert cart.cart[str(book.pk)] == 2


def test_zero_quantity_removes_book(book_factory):
    # Generated with AI, reviewed and modified

    book = book_factory(stock=10)

    cart = make_cart({
        str(book.pk): 2,
    })

    cart.update(book, 0)

    assert cart.cart == {}
    assert cart.session["cart"] == {}


def test_quantity_exceeds_stock(book_factory):
    # Generated with AI, reviewed and modified

    book = book_factory(stock=5)

    cart = make_cart({
        str(book.pk): 2,
    })

    with pytest.raises(ValueError):
        cart.update(book, 6)

    assert cart.cart[str(book.pk)] == 2


def test_cart_total_price(book_factory):
    # Generated with AI, reviewed and modified

    book = book_factory(
        price=Decimal("250.50"),
        stock=10,
    )

    cart = make_cart({
        str(book.pk): 3,
    })

    assert cart.get_total_quantity() == 3
    assert cart.get_total_price() == Decimal("751.50")


def test_out_of_stock_book_preserved(book_factory):
    # Generated with AI, reviewed and modified

    book = book_factory(stock=0)

    cart = make_cart({
        str(book.pk): 2,
    })

    assert len(cart.get_items()) == 1
    assert cart.cart[str(book.pk)] == 2


def test_cart_update_view_negative_quantity(
    rf,
    book_factory,
):
    # Generated with AI, reviewed and modified

    book = book_factory(stock=10)

    cart = make_cart({
        str(book.pk): 2,
    })

    request = rf.post(
        "/cart/update/",
        {"quantity": "-1"},
    )

    request.session = cart.session

    with patch(
        "cart.views.messages.error"
    ) as mock_error:

        response = cart_update(request, book.pk)

    assert response.status_code == 302
    assert request.session["cart"][str(book.pk)] == 2

    mock_error.assert_called_once()


def test_cart_update_view_zero_quantity(
    rf,
    book_factory,
):
    # Generated with AI, reviewed and modified

    book = book_factory(stock=10)

    cart = make_cart({
        str(book.pk): 2,
    })

    request = rf.post(
        "/cart/update/",
        {"quantity": "0"},
    )

    request.session = cart.session

    with patch(
        "cart.views.messages.success"
    ) as mock_success:

        response = cart_update(request, book.pk)

    assert response.status_code == 302
    assert request.session["cart"] == {}

    mock_success.assert_called_once()
