from decimal import Decimal

import pytest

from django.core.exceptions import ValidationError
from django.db.models.deletion import ProtectedError
from django.utils.translation import override

from orders.models import OrderItem


pytestmark = [
    pytest.mark.django_db,
    pytest.mark.unit,
]


@pytest.mark.parametrize(
    "field, value",
    [
        ("quantity", 0),
        ("quantity", -1),
        ("price", Decimal("-0.01")),
        ("price", Decimal("100.999")),
        ("price", Decimal("100000000.00")),
    ],
)
def test_order_item_field_validation(
    order_item_factory,
    field,
    value,
):
    # Generated with AI, reviewed and modified

    item = order_item_factory()

    setattr(item, field, value)

    with pytest.raises(ValidationError) as error:
        item.full_clean()

    assert field in error.value.message_dict


def test_order_item_preserves_purchase_price(
    book_factory,
    order_item_factory,
):
    # Generated with AI, reviewed and modified

    book = book_factory(
        price=Decimal("499.99"),
    )

    item = order_item_factory(
        book=book,
        quantity=3,
    )

    book.price = Decimal("800.00")
    book.save(update_fields=["price"])

    item.refresh_from_db()

    assert item.price == Decimal("499.99")
    assert item.total_price == Decimal("1499.97")
    assert item.book.price == Decimal("800.00")


def test_order_item_protects_book(
    order_item_factory,
):
    # Generated with AI, reviewed and modified

    item = order_item_factory()

    with pytest.raises(ProtectedError):
        item.book.delete()

    assert OrderItem.objects.filter(
        pk=item.pk
    ).exists()


def test_delete_order_cascades_to_items(
    order_item_factory,
):
    # Generated with AI, reviewed and modified

    item = order_item_factory()
    item_id = item.pk

    item.order.delete()

    assert not OrderItem.objects.filter(
        pk=item_id
    ).exists()


def test_order_item_string_representation(
    book_factory,
    order_item_factory,
):
    # Generated with AI, reviewed and modified

    book = book_factory(
        title="Вивчаємо Python",
    )

    item = order_item_factory(
        book=book,
        quantity=3,
    )

    with override("uk"):
        assert str(item) == "Вивчаємо Python — 3 шт."


def test_order_item_default_quantity(
    order_factory,
    book_factory,
):
    # Generated with AI, reviewed and modified

    item = OrderItem(
        order=order_factory(),
        book=book_factory(),
        price=Decimal("0.00"),
    )

    item.full_clean()

    assert item.quantity == 1
    assert item.total_price == Decimal("0.00")
