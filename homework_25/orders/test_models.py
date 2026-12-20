from decimal import Decimal

import pytest

from orders.models import Order, OrderItem


def test_order_default_status():
    """Нове замовлення має статус pending."""

    order = Order()

    assert order.status == Order.Status.PENDING


def test_order_default_total_price():
    """Початкова вартість замовлення дорівнює нулю."""

    order = Order()

    assert order.total_price == Decimal("0.00")


@pytest.mark.parametrize(
    "price, quantity, expected",
    [
        ("500.00", 2, "1000.00"),
        ("750.00", 3, "2250.00"),
        ("99.99", 5, "499.95"),
    ],
)
def test_order_item_total_price(
    price,
    quantity,
    expected,
):
    """Перевірка розрахунку вартості позиції."""

    item = OrderItem(
        price=Decimal(price),
        quantity=quantity,
    )

    assert item.total_price == Decimal(expected)


@pytest.mark.django_db
def test_create_order(order_factory):
    """Перевірка збереження замовлення."""

    order = order_factory(
        total_price=Decimal("1500.00")
    )

    order.refresh_from_db()

    assert order.pk is not None
    assert order.customer_id is not None
    assert order.total_price == Decimal("1500.00")
    assert order.status == Order.Status.PENDING


@pytest.mark.django_db
def test_create_order_item(order_item_factory):
    """Перевірка створення позиції замовлення."""

    item = order_item_factory(quantity=3)

    item.refresh_from_db()

    assert item.pk is not None
    assert item.order_id is not None
    assert item.book_id is not None
    assert item.price == item.book.price
    assert item.total_price == item.price * 3
