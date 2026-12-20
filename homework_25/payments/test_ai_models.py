from decimal import Decimal

import pytest

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from django.utils.translation import override

from payments.models import Payment


pytestmark = [
    pytest.mark.django_db,
    pytest.mark.unit,
]


@pytest.mark.parametrize(
    "field, value",
    [
        ("amount", Decimal("0.00")),
        ("amount", Decimal("-1.00")),
        ("amount", Decimal("100.999")),
        ("amount", Decimal("10000000000.00")),
        ("currency", "USDX"),
        ("status", "invalid_status"),
        ("provider", "invalid_provider"),
    ],
)
def test_payment_field_validation(
    order_factory,
    field,
    value,
):
    # Generated with AI, reviewed and modified

    payment = Payment(
        order=order_factory(),
        amount=Decimal("100.00"),
    )

    setattr(payment, field, value)

    with pytest.raises(ValidationError) as error:
        payment.full_clean()

    assert field in error.value.message_dict


def test_payment_defaults(order_factory):
    # Generated with AI, reviewed and modified

    payment = Payment.objects.create(
        order=order_factory(),
        amount=Decimal("0.01"),
    )

    payment.full_clean()
    payment.refresh_from_db()

    assert payment.status == Payment.Status.PENDING
    assert payment.provider == Payment.Provider.STRIPE
    assert payment.currency == "uah"
    assert payment.paid_at is None

    with override("uk"):

        assert str(payment) == (
            f"Платіж №{payment.pk} — 0.01 UAH (Stripe)"
        )


def test_only_one_paid_payment_per_order(
    order_factory,
):
    # Generated with AI, reviewed and modified

    order = order_factory()

    Payment.objects.create(
        order=order,
        amount=order.total_price,
        status=Payment.Status.PAID,
    )

    with pytest.raises(IntegrityError):

        with transaction.atomic():

            Payment.objects.create(
                order=order,
                amount=order.total_price,
                status=Payment.Status.PAID,
            )

    assert order.payments.filter(
        status=Payment.Status.PAID
    ).count() == 1


def test_failed_payment_allows_new_payment(
    order_factory,
):
    # Generated with AI, reviewed and modified

    order = order_factory()

    Payment.objects.create(
        order=order,
        amount=order.total_price,
        status=Payment.Status.FAILED,
    )

    new_payment = Payment.objects.create(
        order=order,
        amount=order.total_price,
        status=Payment.Status.PENDING,
    )

    assert new_payment.pk is not None
    assert order.payments.count() == 2


@pytest.mark.parametrize(
    "field, value",
    [
        ("stripe_session_id", "cs_test_unique"),
        ("stripe_payment_id", "pi_test_unique"),
    ],
)
def test_stripe_identifier_is_unique(
    order_factory,
    field,
    value,
):
    # Generated with AI, reviewed and modified

    first_order = order_factory()
    second_order = order_factory()

    Payment.objects.create(
        order=first_order,
        amount=first_order.total_price,
        **{field: value},
    )

    with pytest.raises(IntegrityError):

        with transaction.atomic():

            Payment.objects.create(
                order=second_order,
                amount=second_order.total_price,
                **{field: value},
            )

    assert Payment.objects.filter(
        **{field: value}
    ).count() == 1


def test_payment_protects_order(order_factory):
    # Generated with AI, reviewed and modified

    order = order_factory()

    payment = Payment.objects.create(
        order=order,
        amount=order.total_price,
    )

    with pytest.raises(ProtectedError):
        order.delete()

    assert Payment.objects.filter(
        pk=payment.pk
    ).exists()
