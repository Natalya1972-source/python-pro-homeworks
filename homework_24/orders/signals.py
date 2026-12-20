from functools import partial

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Order


def notify_order_status(order_id):
    """Надсилання події про оновлення замовлення."""

    channel_layer = get_channel_layer()

    if channel_layer is None:
        return

    async_to_sync(channel_layer.group_send)(

        f"order_{order_id}",

        {
            "type": "order.status",
        },

    )


@receiver(
    post_save,
    sender=Order,
    dispatch_uid="orders.notify_order_status",
)
def order_saved(
    sender,
    instance,
    created,
    raw=False,
    using=None,
    update_fields=None,
    **kwargs,
):
    """Реакція на збереження замовлення."""

    # Не надсилаємо повідомлення
    # при створенні нового замовлення.

    if created or raw:
        return

    # Перевіряємо, чи оновлювався статус.

    if (
        update_fields is not None
        and "status" not in update_fields
    ):
        return

    # Надсилаємо подію тільки після
    # успішного завершення транзакції.

    transaction.on_commit(

        partial(
            notify_order_status,
            instance.pk,
        ),

        using=using,

        robust=True,

    )
