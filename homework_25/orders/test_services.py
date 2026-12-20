from unittest.mock import patch

import pytest

from orders.emails import send_order_email
from orders.tasks import send_order_email_task


pytestmark = pytest.mark.django_db


@patch(
    "django.core.mail.backends.locmem.EmailBackend.send_messages",
    return_value=1,
)
def test_send_order_email(
    mock_send_messages,
    order_factory,
    order_item_factory,
):
    """Перевірка надсилання підтвердження замовлення."""

    order = order_factory()

    order_item_factory(order=order)

    send_order_email(order)

    mock_send_messages.assert_called_once()

    messages = mock_send_messages.call_args.args[0]

    assert len(messages) == 1
    assert order.customer.email in messages[0].to


@patch(
    "django.core.mail.backends.locmem.EmailBackend.send_messages",
    return_value=1,
)
def test_celery_order_email_task(
    mock_send_messages,
    order_factory,
    order_item_factory,
):
    """Перевірка виконання Celery-завдання."""

    order = order_factory()

    order_item_factory(order=order)

    result = send_order_email_task.delay(order.pk)

    assert result.successful()

    mock_send_messages.assert_called_once()

