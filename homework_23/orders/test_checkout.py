from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.contrib.sessions.backends.db import SessionStore
from django.core import mail
from django.test import TestCase, override_settings

from books.models import Book, Category
from cart.services import Cart
from orders.models import Order, OrderItem
from orders.services import create_order
from orders.tasks import send_order_email_task


User = get_user_model()


@override_settings(
    EMAIL_BACKEND=(
        "django.core.mail.backends.locmem.EmailBackend"
    ),
    CACHES={
        "default": {
            "BACKEND": (
                "django.core.cache.backends.locmem."
                "LocMemCache"
            ),
        },
    },
)
class OrderCheckoutTests(TestCase):

    def setUp(self):

        # Не надсилаємо тестові завдання
        # до справжнього Redis-воркера.

        self.task_patcher = patch(
            "orders.services.send_order_email_task.delay"
        )

        self.mock_delay = self.task_patcher.start()

        self.addCleanup(self.task_patcher.stop)

        self.user = User.objects.create_user(
            username="order_customer",
            email="customer@example.com",
            password="TestPassword123",
        )

        self.category = Category.objects.create(
            name="Тестова категорія",
            slug="test-category",
        )

        self.book = Book.objects.create(
            title="Тестова книга",
            author="Тестовий автор",
            description="Опис книги",
            price=Decimal("490.00"),
            stock=10,
            category=self.category,
        )

        request = SimpleNamespace(
            session=SessionStore()
        )

        self.cart = Cart(request)

        self.cart.add(
            self.book,
            quantity=2,
        )

    def test_create_order(self):
        """Успішне створення замовлення."""

        with self.captureOnCommitCallbacks(
            execute=True
        ):
            order = create_order(
                customer=self.user,
                cart=self.cart,
            )

            # До завершення транзакції
            # завдання ще не передано Celery.

            self.mock_delay.assert_not_called()

        self.assertEqual(
            order.total_price,
            Decimal("980.00"),
        )

        self.assertEqual(
            order.items.count(),
            1,
        )

        self.book.refresh_from_db()

        self.assertEqual(self.book.stock, 8)

        self.assertEqual(self.cart.cart, {})

        self.mock_delay.assert_called_once_with(
            order.pk
        )

    def test_order_email(self):
        """Перевірка фонового електронного листа."""

        with self.captureOnCommitCallbacks(
            execute=True
        ):
            order = create_order(
                customer=self.user,
                cart=self.cart,
            )

        self.mock_delay.assert_called_once_with(
            order.pk
        )

        # Виконуємо завдання безпосередньо,
        # без Redis та окремого воркера.

        self.assertEqual(len(mail.outbox), 0)

        send_order_email_task.run(order.pk)

        self.assertEqual(len(mail.outbox), 1)

        email = mail.outbox[0]

        self.assertEqual(
            email.to,
            [self.user.email],
        )

        self.assertIn(
            str(order.pk),
            email.subject,
        )

        self.assertIn(
            "980.00",
            email.body,
        )

        self.assertIn(
            self.book.title,
            email.body,
        )

    def test_insufficient_stock(self):
        """Недостатня кількість книг."""

        self.book.stock = 1

        self.book.save(
            update_fields=["stock"]
        )

        with self.captureOnCommitCallbacks(
            execute=True
        ):
            with self.assertRaises(ValueError):

                create_order(
                    customer=self.user,
                    cart=self.cart,
                )

        self.assertFalse(
            Order.objects.exists()
        )

        self.assertFalse(
            OrderItem.objects.exists()
        )

        self.assertEqual(len(mail.outbox), 0)

        self.mock_delay.assert_not_called()

        self.assertEqual(
            self.cart.cart[str(self.book.pk)],
            2,
        )

    def test_transaction_rollback(self):
        """Скасування транзакції при помилці."""

        with self.captureOnCommitCallbacks(
            execute=True
        ):

            with patch(
                "orders.services.OrderItem.objects.create",
                side_effect=RuntimeError(
                    "Тестова помилка"
                ),
            ):

                with self.assertRaises(RuntimeError):

                    create_order(
                        customer=self.user,
                        cart=self.cart,
                    )

        self.assertFalse(
            Order.objects.exists()
        )

        self.assertFalse(
            OrderItem.objects.exists()
        )

        self.book.refresh_from_db()

        self.assertEqual(self.book.stock, 10)

        self.assertEqual(len(mail.outbox), 0)

        self.mock_delay.assert_not_called()

        self.assertEqual(
            self.cart.cart[str(self.book.pk)],
            2,
        )
