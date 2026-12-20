from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Exists, OuterRef
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from cart.services import Cart
from payments.demo import demo_enabled
from payments.models import Payment

from .models import Order
from .services import create_order


@login_required
@require_POST
def order_create(request):
    """Створює замовлення авторизованого покупця.

    Передає поточний кошик сервісу оформлення замовлень.
    При помилці повертає покупця до кошика, а при успіху
    перенаправляє на сторінку створеного замовлення.
    """

    cart = Cart(request)

    try:
        order = create_order(
            customer=request.user,
            cart=cart,
        )

    except ValueError as error:
        messages.error(request, str(error))
        return redirect("cart:detail")

    messages.success(
        request,
        f"Замовлення №{order.pk} успішно оформлено!",
    )

    return redirect(
        "orders:detail",
        order_id=order.pk,
    )


@login_required
def order_list(request):
    """Відображає список замовлень поточного користувача.

    Використовує підзапити Exists для визначення статусів
    оплати Stripe, демонстраційної оплати та повернень.
    Сортує замовлення від нових до старих.
    """

    payments = Payment.objects.filter(
        order_id=OuterRef("pk")
    )

    orders = Order.objects.filter(
        customer=request.user,
    ).annotate(

        is_demo_paid=Exists(
            payments.filter(
                status=Payment.Status.PAID,
                provider=Payment.Provider.DEMO,
            )
        ),

        is_stripe_paid=Exists(
            payments.filter(
                status=Payment.Status.PAID,
                provider=Payment.Provider.STRIPE,
            )
        ),

        is_refunded=Exists(
            payments.filter(
                status=Payment.Status.REFUNDED,
            )
        ),

        is_payment_pending=Exists(
            payments.filter(
                status=Payment.Status.PENDING,
            )
        ),

    ).order_by("-created_at")

    return render(
        request,
        "orders/list.html",
        {
            "orders": orders,
        },
    )


@login_required
def order_detail(request, order_id):
    """Відображає детальну інформацію про замовлення.

    Перевіряє належність замовлення поточному користувачу.
    Отримує позиції замовлення, інформацію про платежі
    та доступність демонстраційного режиму оплати.
    """

    order = get_object_or_404(
        Order,
        pk=order_id,
        customer=request.user,
    )

    items = order.items.select_related("book")

    paid_payment = order.payments.filter(
        status=Payment.Status.PAID,
    ).first()

    refunded_payment = order.payments.filter(
        status=Payment.Status.REFUNDED,
    ).first()

    return render(
        request,
        "orders/detail.html",
        {
            "order": order,
            "items": items,
            "paid_payment": paid_payment,
            "refunded_payment": refunded_payment,
            "demo_enabled": demo_enabled(),
        },
    )
