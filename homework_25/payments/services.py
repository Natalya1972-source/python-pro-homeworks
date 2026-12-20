from decimal import Decimal

import stripe

from django.conf import settings

from .models import Payment


def amount_to_minor_units(amount):
    """Перетворення гривень у копійки."""

    return int(amount * Decimal("100"))


class CheckoutError(ValueError):
    """Очікувана помилка підготовки платіжної сесії."""


def create_payment_session(
    payment,
    success_url,
    cancel_url,
):
    """Створення тестової платіжної сесії Stripe."""

    secret_key = settings.STRIPE_SECRET_KEY

    # Дозволяємо тільки тестовий режим
    if not secret_key.startswith("sk_test_"):
        raise CheckoutError(
            "Не налаштовано тестовий ключ Stripe."
        )

    # Перевіряємо статус платежу
    if payment.status != Payment.Status.PENDING:
        raise CheckoutError(
            "Цей платіж не очікує оплати."
        )

    # Перевіряємо, чи існує платіж у базі
    if not payment.pk:
        raise CheckoutError(
            "Платіж ще не збережено."
        )

    # Створюємо клієнт Stripe
    client = stripe.StripeClient(secret_key)

    # Формуємо платіжну сесію
    session = client.v1.checkout.sessions.create(
        {
            "payment_method_types": ["card"],
            "mode": "payment",

            "line_items": [
                {
                    "price_data": {
                        "currency": payment.currency,

                        "product_data": {
                            "name": (
                                f"Книжковий магазин. "
                                f"Замовлення №{payment.order_id}"
                            ),
                        },

                        "unit_amount": amount_to_minor_units(
                            payment.amount
                        ),
                    },

                    "quantity": 1,
                },
            ],

            "metadata": {
                "order_id": str(payment.order_id),
                "payment_id": str(payment.pk),
            },

            "adaptive_pricing": {
                "enabled": False,
            },

            "success_url": success_url,
            "cancel_url": cancel_url,
        },

        options={
            "idempotency_key": (
                f"bookstore-{payment.pk}-"
                f"{payment.created_at.isoformat()}"
            ),
        },
    )

    return session


def validate_payment(payment, session):
    """Перевірка даних платежу від Stripe."""

    # Перевіряємо тестовий режим
    if session.get("livemode") is not False:
        raise ValueError(
            "Дозволені лише тестові платежі."
        )

    # Перевіряємо ідентифікатор сесії
    if not payment.stripe_session_id:
        raise ValueError(
            "Платіжна сесія відсутня."
        )

    if session.get("id") != payment.stripe_session_id:
        raise ValueError(
            "Неправильний ідентифікатор сесії."
        )

    metadata = session.get("metadata") or {}

    # Перевіряємо номер замовлення
    if metadata.get("order_id") != str(payment.order_id):
        raise ValueError(
            "Неправильний номер замовлення."
        )

    # Перевіряємо номер платежу
    if metadata.get("payment_id") != str(payment.pk):
        raise ValueError(
            "Неправильний номер платежу."
        )

    # Перевіряємо суму
    expected_amount = amount_to_minor_units(
        payment.amount
    )

    if session.get("amount_total") != expected_amount:
        raise ValueError(
            "Сума платежу не відповідає замовленню."
        )

    # Перевіряємо валюту
    if session.get("currency") != payment.currency.lower():
        raise ValueError(
            "Неправильна валюта платежу."
        )

    # Перевіряємо статус оплати
    if session.get("payment_status") != "paid":
        raise ValueError(
            "Платіж не завершено."
        )

    # Перевіряємо ідентифікатор платежу
    if not session.get("payment_intent"):
        raise ValueError(
            "Відсутній ідентифікатор платежу Stripe."
        )

    return True


def start_checkout(order, success_url, cancel_url):
    """Підготовка платежу та відкриття Stripe Checkout."""

    from datetime import timedelta

    from django.db import transaction
    from django.utils import timezone

    from orders.models import Order

    if not settings.STRIPE_SECRET_KEY.startswith("sk_test_"):
        raise CheckoutError(
            "Тестова платіжна система ще не налаштована."
        )

    with transaction.atomic():

        # Блокуємо замовлення
        order = Order.objects.select_for_update().get(
            pk=order.pk
        )

        if order.status == Order.Status.CANCELLED:
            raise CheckoutError(
                "Замовлення скасовано."
            )

        if order.total_price <= 0:
            raise CheckoutError(
                "Некоректна сума замовлення."
            )

        # Перевіряємо, чи замовлення вже оплачено
        if order.payments.filter(
            status__in=[
                Payment.Status.PAID,
                Payment.Status.REFUNDED,
            ]
        ).exists():

            raise CheckoutError(
                "Замовлення вже було оплачено."
            )

        # Шукаємо незавершений платіж
        payment = order.payments.filter(
            status=Payment.Status.PENDING
        ).first()

        if payment is None:

            payment = Payment.objects.create(
                order=order,
                amount=order.total_price,
                currency=settings.STRIPE_CURRENCY,
                status=Payment.Status.PENDING,
            )

    # Використовуємо вже створену сесію
    if payment.stripe_session_id:

        client = stripe.StripeClient(
            settings.STRIPE_SECRET_KEY
        )

        session = client.v1.checkout.sessions.retrieve(
            payment.stripe_session_id
        )

    else:

        # Не повторюємо надто старий невизначений платіж
        if timezone.now() - payment.created_at > timedelta(hours=23):
            raise CheckoutError(
                "Потрібна додаткова перевірка платежу."
            )

        session = create_payment_session(
            payment=payment,
            success_url=success_url,
            cancel_url=cancel_url,
        )

        payment.stripe_session_id = session.id

        payment.save(
            update_fields=[
                "stripe_session_id",
                "updated_at",
            ]
        )

    if getattr(session, "livemode", None) is not False:
        raise CheckoutError(
            "Дозволено лише тестову оплату."
        )

    if session.status != "open" or not session.url:
        raise CheckoutError(
            "Платіжна сесія вже завершена або прострочена."
        )

    return session.url
