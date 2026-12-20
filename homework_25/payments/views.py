import logging

import stripe

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views.decorators.http import require_POST

from orders.models import Order

from .services import CheckoutError, start_checkout


logger = logging.getLogger(__name__)


@login_required
@require_POST
def checkout_view(request, order_id):
    """Ініціює тестову оплату замовлення через Stripe.

    Доступна лише авторизованому власнику замовлення
    за допомогою POST-запиту.

    У разі успіху перенаправляє покупця до Stripe Checkout,
    а при помилці повертає на сторінку замовлення.

    Очікувані бізнес-помилки показує користувачу,
    технічні помилки записує в журнал.
    """

    order = get_object_or_404(
        Order,
        pk=order_id,
        customer=request.user,
    )

    detail_url = reverse(
        "orders:detail",
        kwargs={"order_id": order.pk},
    )

    success_url = request.build_absolute_uri(
        detail_url + "?payment=success"
    )

    cancel_url = request.build_absolute_uri(
        detail_url + "?payment=cancel"
    )

    try:

        payment_url = start_checkout(
            order=order,
            success_url=success_url,
            cancel_url=cancel_url,
        )

        return redirect(payment_url)

    except CheckoutError as error:

        messages.warning(
            request,
            str(error),
        )

    except stripe.StripeError:

        logger.exception(
            "Помилка Stripe для замовлення №%s",
            order.pk,
        )

        messages.error(
            request,
            "Не вдалося підключитися до платіжної системи.",
        )

    except ValueError:

        logger.exception(
            "Неочікувана помилка оплати замовлення №%s",
            order.pk,
        )

        messages.error(
            request,
            "Не вдалося підготувати оплату замовлення.",
        )

    return redirect(
        "orders:detail",
        order_id=order.pk,
    )