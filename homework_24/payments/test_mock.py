from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from payments.models import Payment
from payments.services import start_checkout


pytestmark = pytest.mark.django_db


SUCCESS_URL = "https://example.com/payment/success/"
CANCEL_URL = "https://example.com/payment/cancel/"
CHECKOUT_URL = "https://example.com/test-checkout/"


@pytest.fixture
def stripe_settings(settings):
    """Тестові налаштування Stripe."""

    settings.STRIPE_SECRET_KEY = "sk_test_mock_only"
    settings.STRIPE_CURRENCY = "uah"

    return settings


@pytest.fixture
def mock_session():
    """Імітація відповіді Stripe."""

    return SimpleNamespace(
        id="cs_test_mock_session",
        url=CHECKOUT_URL,
        livemode=False,
        status="open",
    )


# ======================================
# 1. СТВОРЕННЯ ПЛАТІЖНОЇ СЕСІЇ
# ======================================

def test_create_stripe_session(
    stripe_settings,
    mock_session,
    order_factory,
):

    order = order_factory(
        total_price=Decimal("750.00")
    )

    with patch(
        "payments.services.stripe.StripeClient"
    ) as mock_stripe:

        sessions = (
            mock_stripe.return_value
            .v1.checkout.sessions
        )

        sessions.create.return_value = mock_session

        result = start_checkout(
            order=order,
            success_url=SUCCESS_URL,
            cancel_url=CANCEL_URL,
        )

        mock_stripe.assert_called_once_with(
            "sk_test_mock_only"
        )

        sessions.create.assert_called_once()
        sessions.retrieve.assert_not_called()

        call = sessions.create.call_args

        payload = call.args[0]

        assert payload["mode"] == "payment"

        assert (
            payload["line_items"][0]
            ["price_data"]["unit_amount"]
            == 75000
        )

        assert (
            payload["metadata"]["order_id"]
            == str(order.pk)
        )

        assert payload["success_url"] == SUCCESS_URL

        assert payload["cancel_url"] == CANCEL_URL

        payment = Payment.objects.get(order=order)

        assert (
            call.kwargs["options"]["idempotency_key"]
            == (
                f"bookstore-{payment.pk}-"
                f"{payment.created_at.isoformat()}"
            )
        )

    assert result == CHECKOUT_URL

    assert (
        payment.stripe_session_id
        == mock_session.id
    )

    assert payment.status == Payment.Status.PENDING

    assert payment.amount == Decimal("750.00")


# ======================================
# 2. ПОВТОРНЕ ВИКОРИСТАННЯ СЕСІЇ
# ======================================

def test_reuse_stripe_session(
    stripe_settings,
    mock_session,
    order_factory,
):

    order = order_factory(
        total_price=Decimal("750.00")
    )

    Payment.objects.create(
        order=order,
        amount=order.total_price,
        currency="uah",
        provider=Payment.Provider.STRIPE,
        status=Payment.Status.PENDING,
        stripe_session_id=mock_session.id,
    )

    with patch(
        "payments.services.stripe.StripeClient"
    ) as mock_stripe:

        sessions = (
            mock_stripe.return_value
            .v1.checkout.sessions
        )

        sessions.retrieve.return_value = mock_session

        result = start_checkout(
            order=order,
            success_url=SUCCESS_URL,
            cancel_url=CANCEL_URL,
        )

        sessions.retrieve.assert_called_once_with(
            mock_session.id
        )

        sessions.create.assert_not_called()

    assert result == CHECKOUT_URL

    assert Payment.objects.filter(
        order=order
    ).count() == 1


# ======================================
# 3. ЗАБОРОНА НЕТЕСТОВОГО КЛЮЧА
# ======================================

def test_invalid_stripe_key(
    settings,
    order_factory,
):

    settings.STRIPE_SECRET_KEY = "invalid_key"

    order = order_factory()

    with patch(
        "payments.services.stripe.StripeClient"
    ) as mock_stripe:

        with pytest.raises(ValueError):

            start_checkout(
                order=order,
                success_url=SUCCESS_URL,
                cancel_url=CANCEL_URL,
            )

        mock_stripe.assert_not_called()

    assert not Payment.objects.filter(
        order=order
    ).exists()


# ======================================
# 4. ЗАБОРОНА РЕАЛЬНОЇ ОПЛАТИ
# ======================================

def test_reject_live_stripe_session(
    stripe_settings,
    mock_session,
    order_factory,
):

    order = order_factory()

    mock_session.livemode = True

    with patch(
        "payments.services.stripe.StripeClient"
    ) as mock_stripe:

        sessions = (
            mock_stripe.return_value
            .v1.checkout.sessions
        )

        sessions.create.return_value = mock_session

        with pytest.raises(
            ValueError,
            match="Дозволено лише тестову оплату",
        ):

            start_checkout(
                order=order,
                success_url=SUCCESS_URL,
                cancel_url=CANCEL_URL,
            )

        sessions.create.assert_called_once()
