import logging

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone
from django.views.decorators.http import require_POST

from orders.models import Order

from .models import Payment


logger = logging.getLogger(__name__)


def demo_enabled():
    """Перевірка доступності навчального режиму."""

    return (
        settings.DEBUG
        and getattr(
            settings,
            "PAYMENT_DEMO_ENABLED",
            False,
        )
        and not settings.STRIPE_SECRET_KEY
    )


@transaction.atomic
def create_demo_payment(order):
    """Створення навчального платежу."""

    if not demo_enabled():
        raise ValueError(
            "Навчальна оплата недоступна."
        )

    # Блокуємо замовлення
    order = Order.objects.select_for_update().get(
        pk=order.pk
    )

    # Перевіряємо статус замовлення
    if order.status == Order.Status.CANCELLED:
        raise ValueError(
            "Замовлення скасовано."
        )

    # Перевіряємо суму
    if order.total_price <= 0:
        raise ValueError(
            "Некоректна сума замовлення."
        )

    # Захист від повторної оплати
    if order.payments.filter(
        status__in=[
            Payment.Status.PAID,
            Payment.Status.REFUNDED,
        ]
    ).exists():

        raise ValueError(
            "Замовлення вже було оплачено."
        )

    # Не змішуємо Stripe та навчальні платежі
    if order.payments.filter(
        provider=Payment.Provider.STRIPE
    ).exists():

        raise ValueError(
            "Для замовлення вже існує платіж Stripe."
        )

    # Створюємо навчальний платіж
    payment = Payment.objects.create(
        order=order,
        provider=Payment.Provider.DEMO,
        amount=order.total_price,
        currency="uah",
        status=Payment.Status.PAID,
        paid_at=timezone.now(),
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
            "Навчальний платіж №%s створено.",
            payment.pk,
        )
    )

    return payment


@login_required
@require_POST
def demo_checkout(request, order_id):
    """Обробляє навчальну оплату замовлення.

    Перевіряє доступність демонстраційного режиму,
    авторизацію користувача та належність замовлення.

    Створює навчальний платіж без списання реальних
    коштів і перенаправляє на сторінку замовлення.
    """

    if not demo_enabled():
        raise Http404()

    order = get_object_or_404(
        Order,
        pk=order_id,
        customer=request.user,
    )

    try:

        payment = create_demo_payment(order)

        messages.success(
            request,
            f"Навчальна оплата №{payment.pk} "
            f"успішно виконана! "
            f"Реальні кошти не списано.",
        )

    except ValueError as error:

        messages.warning(
            request,
            str(error),
        )

    return redirect(
        "orders:detail",
        order_id=order.pk,
    )
