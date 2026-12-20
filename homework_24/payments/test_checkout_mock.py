from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import patch

import pytest
import stripe

from django.urls import reverse

from payments.models import Payment


pytestmark = [
    pytest.mark.django_db,
    pytest.mark.integration,
]


CHECKOUT_URL = "https://example.com/test-checkout/"


@pytest.fixture
def stripe_settings(settings):

    settings.STRIPE_SECRET_KEY = "sk_test_mock_only"
    settings.STRIPE_CURRENCY = "uah"

    return settings


# ======================================
# SUCCESSFUL CHECKOUT
# ======================================

def test_checkout_view_success(
    client,
    order_factory,
    stripe_settings,
):

    order = order_factory(
        total_price=Decimal("750.00")
    )

    client.force_login(order.customer)

    url = reverse(
        "payments:checkout",
        args=[order.pk],
    )

    mock_session = SimpleNamespace(
        id="cs_test_checkout_mock",
        url=CHECKOUT_URL,
        status="open",
        livemode=False,
    )

    with patch(
        "payments.services.stripe.StripeClient"
    ) as mock_stripe:

        sessions = (
            mock_stripe.return_value
            .v1.checkout.sessions
        )

        sessions.create.return_value = mock_session

        response = client.post(url)

        sessions.create.assert_called_once()

    assert response.status_code == 302

    assert response.url == CHECKOUT_URL

    payment = Payment.objects.get(
        order=order
    )

    assert payment.amount == Decimal("750.00")

    assert payment.status == Payment.Status.PENDING

    assert (
        payment.stripe_session_id
        == mock_session.id
    )


# ======================================
# STRIPE ERROR
# ======================================

def test_checkout_stripe_error(
    client,
    order_factory,
    stripe_settings,
):

    order = order_factory()

    client.force_login(order.customer)

    url = reverse(
        "payments:checkout",
        args=[order.pk],
    )

    with patch(
        "payments.services.stripe.StripeClient"
    ) as mock_stripe:

        sessions = (
            mock_stripe.return_value
            .v1.checkout.sessions
        )

        sessions.create.side_effect = stripe.StripeError(
            "Mock Stripe service unavailable"
        )

        response = client.post(url)

        sessions.create.assert_called_once()

    assert response.status_code == 302

    assert response.url == reverse(
        "orders:detail",
        args=[order.pk],
    )

    payment = Payment.objects.get(order=order)

    assert payment.status == Payment.Status.PENDING

    assert not payment.stripe_session_id


# ======================================
# OTHER CUSTOMER
# ======================================

def test_checkout_other_customer(
    client,
    order_factory,
    user_factory,
    stripe_settings,
):

    order = order_factory()

    another_user = user_factory()

    client.force_login(another_user)

    url = reverse(
        "payments:checkout",
        args=[order.pk],
    )

    with patch(
        "payments.services.stripe.StripeClient"
    ) as mock_stripe:

        response = client.post(url)

        mock_stripe.assert_not_called()

    assert response.status_code == 404

    assert not Payment.objects.filter(
        order=order
    ).exists()


# ======================================
# ANONYMOUS USER
# ======================================

def test_checkout_requires_login(
    client,
    order_factory,
    stripe_settings,
):

    order = order_factory()

    url = reverse(
        "payments:checkout",
        args=[order.pk],
    )

    with patch(
        "payments.services.stripe.StripeClient"
    ) as mock_stripe:

        response = client.post(url)

        mock_stripe.assert_not_called()

    assert response.status_code == 302

    assert response.url.startswith(
        reverse("login")
    )

    assert not Payment.objects.filter(
        order=order
    ).exists()
