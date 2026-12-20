import pytest

from django.utils.translation import override

from orders.models import Order


pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    "status, expected",
    [
        (Order.Status.PENDING, "New"),
        (Order.Status.PROCESSING, "Processing"),
        (Order.Status.COMPLETED, "Completed"),
    ],
)
def test_order_status_translation(status, expected):

    with override("en"):

        order = Order(status=status)

        assert order.get_status_display() == expected


@pytest.mark.parametrize(
    "language, expected",
    [
        ("uk", "Замовлення №7"),
        ("en", "Order No. 7"),
    ],
)
def test_order_string_translation(language, expected):

    with override(language):

        order = Order(pk=7)

        assert str(order) == expected
