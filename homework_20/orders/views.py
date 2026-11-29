from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from cart.services import Cart

from .models import Order
from .services import create_order


@login_required
@require_POST
def order_create(request):
    """Оформлення замовлення."""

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

    return redirect("orders:detail", order_id=order.pk)


@login_required
def order_list(request):
    """Історія замовлень покупця."""

    orders = Order.objects.filter(
        customer=request.user,
    ).order_by("-created_at")

    return render(
        request,
        "orders/list.html",
        {"orders": orders},
    )


@login_required
def order_detail(request, order_id):
    """Детальна інформація про замовлення."""

    order = get_object_or_404(
        Order,
        pk=order_id,
        customer=request.user,
    )

    items = order.items.select_related("book")

    return render(
        request,
        "orders/detail.html",
        {
            "order": order,
            "items": items,
        },
    )
