from unittest.mock import patch

import pytest
import stripe

from django.contrib import messages
from django.contrib.messages import get_messages
from django.urls import reverse

from orders.models import Order
from payments.models import Payment


pytestmark = pytest.mark.django_db


def test_checkout_cancelled_order_warning(
    client,
    order_factory,
    settings,
):
    # Generated with AI, reviewed and modified

    settings.STRIPE_SECRET_KEY = "sk_test_mock_only"

    order = order_factory(
        status=Order.Status.CANCELLED,
    )

    client.force_login(order.customer)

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
    assert response.url == reverse(
        "orders:detail",
        args=[order.pk],
    )

    notifications = list(
        get_messages(response.wsgi_request)
    )

    assert any(
        message.level == messages.WARNING
        and str(message) == "Замовлення скасовано."
        for message in notifications
    )

    assert not Payment.objects.filter(
        order=order
    ).exists()


def test_checkout_unexpected_value_error(
    client,
    order_factory,
):
    # Generated with AI, reviewed and modified

    order = order_factory()

    client.force_login(order.customer)

    url = reverse(
        "payments:checkout",
        args=[order.pk],
    )

    with (
        patch(
            "payments.views.start_checkout",
            side_effect=ValueError(
                "Internal technical information"
            ),
        ),
        patch(
            "payments.views.logger.exception"
        ) as mock_logger,
    ):

        response = client.post(url)

    assert response.status_code == 302

    assert response.url == reverse(
        "orders:detail",
        args=[order.pk],
    )

    notifications = list(
        get_messages(response.wsgi_request)
    )

    assert any(
        message.level == messages.ERROR
        and str(message) ==
        "Не вдалося підготувати оплату замовлення."
        for message in notifications
    )

    assert all(
        "Internal technical information"
        not in str(message)
        for message in notifications
    )

    mock_logger.assert_called_once()


def test_checkout_stripe_error_message(
    client,
    order_factory,
):
    # Generated with AI, reviewed and modified

    order = order_factory()

    client.force_login(order.customer)

    url = reverse(
        "payments:checkout",
        args=[order.pk],
    )

    with patch(
        "payments.views.start_checkout",
        side_effect=stripe.StripeError(
            "Internal Stripe service error"
        ),
    ):

        response = client.post(url)

    assert response.status_code == 302

    notifications = list(
        get_messages(response.wsgi_request)
    )

    assert any(
        message.level == messages.ERROR
        and str(message) ==
        "Не вдалося підключитися до платіжної системи."
        for message in notifications
    )

    assert all(
        "Internal Stripe service error"
        not in str(message)
        for message in notifications
    )


def test_checkout_get_not_allowed(
    client,
    order_factory,
):
    # Generated with AI, reviewed and modified

    order = order_factory()

    client.force_login(order.customer)

    url = reverse(
        "payments:checkout",
        args=[order.pk],
    )

    with patch(
        "payments.views.start_checkout"
    ) as mock_checkout:

        response = client.get(url)

        mock_checkout.assert_not_called()

    assert response.status_code == 405
