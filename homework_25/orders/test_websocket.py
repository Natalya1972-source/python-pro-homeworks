from decimal import Decimal

from channels.db import database_sync_to_async
from channels.testing import WebsocketCommunicator

from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import Client
from django.test import TransactionTestCase
from django.test import override_settings

from book_store.asgi import application
from orders.models import Order


User = get_user_model()


@override_settings(
    CHANNEL_LAYERS={
        "default": {
            "BACKEND": (
                "channels.layers.InMemoryChannelLayer"
            ),
        },
    },
    CACHES={
        "default": {
            "BACKEND": (
                "django.core.cache.backends.locmem."
                "LocMemCache"
            ),
        },
    },
)
class OrderWebSocketTests(TransactionTestCase):

    def setUp(self):

        # Створюємо власника замовлення.

        self.customer = User.objects.create_user(

            username="ws_customer",

            email="customer@example.com",

            password="TestPassword123",

        )


        # Створюємо іншого користувача.

        self.other_customer = User.objects.create_user(

            username="ws_other",

            email="other@example.com",

            password="TestPassword123",

        )


        # Створюємо тестове замовлення.

        self.order = Order.objects.create(

            customer=self.customer,

            status=Order.Status.PENDING,

            total_price=Decimal("490.00"),

        )


        # Створюємо сесії користувачів.

        self.customer_cookie = self.get_session_cookie(
            self.customer
        )

        self.other_customer_cookie = self.get_session_cookie(
            self.other_customer
        )


    def get_session_cookie(self, user):
        """Створення авторизованої сесії."""

        client = Client()

        client.force_login(user)

        cookie_name = settings.SESSION_COOKIE_NAME

        cookie_value = client.cookies[
            cookie_name
        ].value

        return (
            f"{cookie_name}={cookie_value}"
        ).encode()


    def get_communicator(self, cookie=None):
        """Створення тестового WebSocket."""

        headers = [

            (b"host", b"localhost:8000"),

            (b"origin", b"http://localhost:8000"),

        ]

        if cookie:

            headers.append(
                (b"cookie", cookie)
            )

        return WebsocketCommunicator(

            application,

            f"/ws/orders/{self.order.pk}/",

            headers=headers,

        )


    async def test_customer_connection(self):
        """Власник може підключитися до замовлення."""

        communicator = self.get_communicator(
            self.customer_cookie
        )

        try:

            connected, _ = await communicator.connect(
                timeout=5
            )

            self.assertTrue(connected)

            response = await communicator.receive_json_from(
                timeout=5
            )

            self.assertEqual(

                response["order_id"],

                self.order.pk,

            )

            self.assertEqual(

                response["status"],

                "pending",

            )

        finally:

            await communicator.disconnect()


    async def test_anonymous_connection(self):
        """Неавторизований користувач не підключається."""

        communicator = self.get_communicator()

        try:

            connected, code = await communicator.connect(
                timeout=5
            )

            self.assertFalse(connected)

            self.assertEqual(code, 4401)

        finally:

            await communicator.disconnect()


    async def test_other_customer_connection(self):
        """Заборона доступу до чужого замовлення."""

        communicator = self.get_communicator(
            self.other_customer_cookie
        )

        try:

            connected, code = await communicator.connect(
                timeout=5
            )

            self.assertFalse(connected)

            self.assertEqual(code, 4403)

        finally:

            await communicator.disconnect()


    @database_sync_to_async
    def change_order_status(self):
        """Зміна статусу тестового замовлення."""

        order = Order.objects.get(

            pk=self.order.pk,

        )

        order.status = Order.Status.PROCESSING

        order.save(

            update_fields=[
                "status",
                "updated_at",
            ],

        )


    async def test_live_status_update(self):
        """Перевірка живого оновлення статусу."""

        communicator = self.get_communicator(
            self.customer_cookie
        )

        try:

            connected, _ = await communicator.connect(
                timeout=5
            )

            self.assertTrue(connected)


            # Отримуємо початковий статус.

            initial = await communicator.receive_json_from(
                timeout=5
            )

            self.assertEqual(

                initial["status"],

                "pending",

            )


            # Змінюємо статус замовлення.

            await self.change_order_status()


            # Отримуємо новий статус через WebSocket.

            updated = await communicator.receive_json_from(
                timeout=5
            )

            self.assertEqual(

                updated["status"],

                "processing",

            )

            self.assertEqual(

                updated["order_id"],

                self.order.pk,

            )

        finally:

            await communicator.disconnect()
