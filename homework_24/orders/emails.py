import logging

from django.conf import settings
from django.core.mail import send_mail


logger = logging.getLogger(__name__)


def send_order_email(order):
    """Відправка листа після оформлення замовлення."""

    customer_email = order.customer.email

    if not customer_email:
        logger.warning(
            "У покупця замовлення №%s відсутній email.",
            order.pk,
        )
        return

    subject = (
        f"Ваше замовлення №{order.pk} "
        f"успішно оформлено!"
    )

    lines = [
        "Вітаємо!",
        "",
        "Дякуємо за замовлення у магазині "
        "«Моя книжкова полиця»!",
        "",
        f"Номер замовлення: №{order.pk}",
        "",
        "Ваше замовлення:",
    ]

    items = order.items.select_related("book")

    for item in items:

        lines.append(
            f"{item.book.title} — "
            f"{item.quantity} шт. × "
            f"{item.price:.2f} грн = "
            f"{item.total_price:.2f} грн"
        )

    lines.extend([
        "",
        f"Загальна вартість: "
        f"{order.total_price:.2f} грн",
        "",
        "Ваше замовлення успішно оформлено.",
        "Очікуємо на оплату.",
        "",
        "Дякуємо, що обираєте нас!",
        "",
        "З повагою,",
        "Команда «Моя книжкова полиця»",
    ])

    message = "\n".join(lines)

    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[customer_email],
        fail_silently=False,
    )

    logger.info(
        "Сформовано підтвердження замовлення №%s",
        order.pk,
    )
