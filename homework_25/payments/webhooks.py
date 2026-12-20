import json
import logging

import stripe

from django.conf import settings
from django.db import transaction
from django.http import HttpResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from orders.models import Order

from .models import Payment
from .services import validate_payment


logger = logging.getLogger(__name__)


@transaction.atomic
def confirm_payment(session):
    """Атомарне підтвердження платежу Stripe."""

    session_id = session.get("id")

    if not session_id:
        raise ValueError(
            "Відсутній ідентифікатор сесії."
        )

    payment = Payment.objects.get(
        stripe_session_id=session_id,
        provider=Payment.Provider.STRIPE,
    )

    # Блокуємо замовлення
    order = Order.objects.select_for_update().get(
        pk=payment.order_id
    )

    # Блокуємо платіж
    payment = Payment.objects.select_for_update().get(
        pk=payment.pk
    )

    # Перевіряємо дані платежу
    validate_payment(payment, session)

    if payment.amount != order.total_price:
        raise ValueError(
            "Сума платежу не відповідає замовленню."
        )

    payment_id = session.get("payment_intent")

    # Захист від повторної обробки
    if payment.status == Payment.Status.PAID:

        if payment.stripe_payment_id != payment_id:
            raise ValueError(
                "Ідентифікатор платежу не збігається."
            )

        return payment

    if payment.status != Payment.Status.PENDING:
        raise ValueError(
            "Некоректний статус платежу."
        )

    # Перевіряємо інші платежі замовлення
    if order.payments.exclude(
        pk=payment.pk
    ).filter(
        status__in=[
            Payment.Status.PAID,
            Payment.Status.REFUNDED,
        ]
    ).exists():

        raise ValueError(
            "Замовлення вже було оплачено."
        )

    # Підтверджуємо оплату
    payment.status = Payment.Status.PAID
    payment.stripe_payment_id = payment_id
    payment.paid_at = timezone.now()

    payment.save(
        update_fields=[
            "status",
            "stripe_payment_id",
            "paid_at",
            "updated_at",
        ]
    )

    # Оновлюємо статус замовлення
    if order.status == Order.Status.PENDING:

        order.status = Order.Status.PROCESSING

        order.save(
            update_fields=[
                "status",
                "updated_at",
            ]
        )

    transaction.on_commit(
        lambda: logger.info(
            "Підтверджено платіж Stripe №%s",
            payment.pk,
        )
    )

    return payment


@csrf_exempt
@require_POST
def stripe_webhook(request):
    """Обробляє webhook-повідомлення від Stripe.

    Перевіряє цифровий підпис та тестовий режим події.
    Передає завершені оплачені сесії сервісу підтвердження.

    Повертає відповідний HTTP-статус залежно від
    результату перевірки та обробки повідомлення.
    """

    secret = settings.STRIPE_WEBHOOK_SECRET

    if not secret:
        return HttpResponse(status=503)

    payload = request.body

    signature = request.headers.get(
        "Stripe-Signature", ""
    )

    try:

        # Перевіряємо цифровий підпис Stripe
        stripe.Webhook.construct_event(
            payload,
            signature,
            secret,
        )

        event = json.loads(payload)

    except (
        ValueError,
        stripe.SignatureVerificationError,
    ):

        logger.warning(
            "Некоректний підпис webhook."
        )

        return HttpResponse(status=400)

    # Дозволяємо тільки тестові платежі
    if event.get("livemode") is not False:
        return HttpResponse(status=400)

    # Перевіряємо тип події
    if event.get("type") not in (
        "checkout.session.completed",
        "checkout.session.async_payment_succeeded",
    ):

        return HttpResponse(status=200)

    session = event.get("data", {}).get("object", {})

    if session.get("payment_status") != "paid":
        return HttpResponse(status=200)

    try:

        confirm_payment(session)

    except (
        Payment.DoesNotExist,
        Order.DoesNotExist,
        ValueError,
    ) as error:

        logger.warning(
            "Платіж не підтверджено: %s",
            error,
        )

        return HttpResponse(status=400)

    return HttpResponse(status=200)
