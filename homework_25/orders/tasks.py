from celery import shared_task

from .emails import send_order_email
from .models import Order


@shared_task
def test_celery_task():
    """Перевірка роботи Celery."""

    return "Celery працює!"


@shared_task
def send_order_email_task(order_id):
    """Фонова відправка листа про замовлення."""

    order = (
        Order.objects
        .select_related("customer")
        .get(pk=order_id)
    )

    send_order_email(order)

    return {
        "order_id": order_id,
        "status": "processed",
    }
