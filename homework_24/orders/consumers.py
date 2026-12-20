from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer

from .models import Order


class OrderStatusConsumer(AsyncJsonWebsocketConsumer):

    async def connect(self):
        """Підключення WebSocket."""

        self.group_name = None

        user = self.scope["user"]

        # Перевіряємо авторизацію.

        if not user.is_authenticated:

            await self.close(code=4401)

            return

        # Отримуємо номер замовлення.

        self.order_id = self.scope[
            "url_route"
        ]["kwargs"]["order_id"]

        self.customer_id = user.pk

        # Перевіряємо власника замовлення.

        status = await self.get_order_status()

        if status is None:

            await self.close(code=4403)

            return

        # Окрема група для кожного замовлення.

        group_name = f"order_{self.order_id}"

        await self.channel_layer.group_add(
            group_name,
            self.channel_name,
        )

        self.group_name = group_name

        # Приймаємо WebSocket-з'єднання.

        await self.accept()

        # Надсилаємо поточний статус.

        await self.send_current_status()


    async def disconnect(self, close_code):
        """Закриття WebSocket."""

        if self.group_name:

            await self.channel_layer.group_discard(
                self.group_name,
                self.channel_name,
            )


    async def order_status(self, event):
        """Отримання події оновлення статусу."""

        await self.send_current_status()


    async def send_current_status(self):
        """Надсилання статусу покупцеві."""

        status = await self.get_order_status()

        if status is None:

            await self.close(code=4403)

            return

        await self.send_json(
            {
                "order_id": self.order_id,
                "status": status,
            }
        )


    @database_sync_to_async
    def get_order_status(self):
        """Безпечне отримання даних з PostgreSQL."""

        return (
            Order.objects
            .filter(
                pk=self.order_id,
                customer_id=self.customer_id,
            )
            .values_list(
                "status",
                flat=True,
            )
            .first()
        )
