import hashlib
import hmac
import json
import time

from decimal import Decimal

import pytest

from django.contrib.auth import get_user_model
from django.test import (
    TestCase,
    SimpleTestCase,
    override_settings,
)
from django.urls import reverse

from orders.models import Order
from payments.models import Payment
from payments.services import amount_to_minor_units


User = get_user_model()


# ======================================
# 1. ПЕРЕВІРКА РОЗРАХУНКУ СУМИ
# ======================================

class AmountTests(SimpleTestCase):

    def test_amount_conversion(self):
        """Перетворення гривень у копійки."""

        self.assertEqual(
            amount_to_minor_units(Decimal("490.00")),
            49000,
        )

    def test_decimal_amount_conversion(self):
        """Перевірка суми з копійками."""

        self.assertEqual(
            amount_to_minor_units(Decimal("125.75")),
            12575,
        )


# ======================================
# 2. ТЕСТУВАННЯ НАВЧАЛЬНОЇ ОПЛАТИ
# ======================================

@pytest.mark.integration
@override_settings(
    DEBUG=True,
    PAYMENT_DEMO_ENABLED=True,
    STRIPE_SECRET_KEY="",
)
class DemoPaymentTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            username="test_customer",
            email="customer@example.com",
            password="TestPassword123",
        )

        self.other_user = User.objects.create_user(
            username="other_customer",
            email="other@example.com",
            password="TestPassword123",
        )

        self.order = Order.objects.create(
            customer=self.user,
            total_price=Decimal("490.00"),
            status=Order.Status.PENDING,
        )

        self.client.force_login(self.user)

        self.url = reverse(
            "payments:demo",
            args=[self.order.pk],
        )

    def test_successful_demo_payment(self):
        """Успішна навчальна оплата."""

        response = self.client.post(self.url)

        self.assertEqual(response.status_code, 302)

        payment = Payment.objects.get(
            order=self.order
        )

        self.assertEqual(
            payment.status,
            Payment.Status.PAID,
        )

        self.assertEqual(
            payment.provider,
            Payment.Provider.DEMO,
        )

        self.assertEqual(
            payment.amount,
            Decimal("490.00"),
        )

        self.assertIsNotNone(payment.paid_at)

        self.order.refresh_from_db()

        self.assertEqual(
            self.order.status,
            Order.Status.PROCESSING,
        )

    def test_duplicate_payment(self):
        """Захист від повторної оплати."""

        self.client.post(self.url)
        self.client.post(self.url)

        self.assertEqual(
            Payment.objects.filter(
                order=self.order
            ).count(),
            1,
        )

    def test_other_customer_payment(self):
        """Заборона оплати чужого замовлення."""

        self.client.force_login(self.other_user)

        response = self.client.post(self.url)

        self.assertEqual(response.status_code, 404)
        self.assertFalse(Payment.objects.exists())

    def test_cancelled_order(self):
        """Заборона оплати скасованого замовлення."""

        self.order.status = Order.Status.CANCELLED
        self.order.save()

        self.client.post(self.url)

        self.assertFalse(Payment.objects.exists())

    @override_settings(PAYMENT_DEMO_ENABLED=False)
    def test_disabled_demo(self):
        """Навчальний режим вимкнено."""

        response = self.client.post(self.url)

        self.assertEqual(response.status_code, 404)
        self.assertFalse(Payment.objects.exists())

    @override_settings(DEBUG=False)
    def test_production_demo_disabled(self):
        """Симуляція недоступна у production."""

        response = self.client.post(self.url)

        self.assertEqual(response.status_code, 404)
        self.assertFalse(Payment.objects.exists())

    def test_get_request_not_allowed(self):
        """Оплату дозволено лише через POST."""

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 405)
        self.assertFalse(Payment.objects.exists())

    def test_zero_amount(self):
        """Заборона оплати нульової суми."""

        self.order.total_price = Decimal("0.00")
        self.order.save()

        self.client.post(self.url)

        self.assertFalse(Payment.objects.exists())


# ======================================
# 3. ТЕСТУВАННЯ STRIPE WEBHOOK
# ======================================

@override_settings(
    STRIPE_WEBHOOK_SECRET="whsec_local_unit_test_only",
)
class StripeWebhookTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            username="stripe_customer",
            email="stripe@example.com",
            password="TestPassword123",
        )

        self.order = Order.objects.create(
            customer=self.user,
            total_price=Decimal("490.00"),
            status=Order.Status.PENDING,
        )

        self.payment = Payment.objects.create(
            order=self.order,
            provider=Payment.Provider.STRIPE,
            amount=Decimal("490.00"),
            currency="uah",
            status=Payment.Status.PENDING,
            stripe_session_id="cs_test_bookstore",
        )

        self.url = reverse("payments:webhook")

        self.session = {
            "id": "cs_test_bookstore",
            "object": "checkout.session",
            "livemode": False,
            "amount_total": 49000,
            "currency": "uah",
            "payment_status": "paid",
            "payment_intent": "pi_test_bookstore",
            "metadata": {
                "order_id": str(self.order.pk),
                "payment_id": str(self.payment.pk),
            },
        }

    def send_webhook(
        self,
        session=None,
        valid_signature=True,
        livemode=False,
    ):
        """Формування локального тестового webhook."""

        timestamp = int(time.time())

        event = {
            "id": "evt_test_bookstore",
            "object": "event",
            "type": "checkout.session.completed",
            "created": timestamp,
            "livemode": livemode,
            "data": {
                "object": (
                    session
                    if session is not None
                    else self.session
                ),
            },
        }

        payload = json.dumps(event)

        secret = "whsec_local_unit_test_only"

        if not valid_signature:
            secret = "incorrect_test_secret"

        signed_payload = (
            f"{timestamp}.{payload}"
        )

        signature = hmac.new(
            secret.encode("utf-8"),
            signed_payload.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

        header = (
            f"t={timestamp},v1={signature}"
        )

        return self.client.post(
            self.url,
            data=payload,
            content_type="application/json",
            HTTP_STRIPE_SIGNATURE=header,
        )

    def assert_payment_pending(self):
        """Перевірка, що оплату не підтверджено."""

        self.payment.refresh_from_db()
        self.order.refresh_from_db()

        self.assertEqual(
            self.payment.status,
            Payment.Status.PENDING,
        )

        self.assertEqual(
            self.order.status,
            Order.Status.PENDING,
        )

        self.assertIsNone(self.payment.paid_at)

    def test_successful_webhook(self):
        """Підтвердження тестового платежу."""

        response = self.send_webhook()

        self.assertEqual(response.status_code, 200)

        self.payment.refresh_from_db()
        self.order.refresh_from_db()

        self.assertEqual(
            self.payment.status,
            Payment.Status.PAID,
        )

        self.assertEqual(
            self.payment.stripe_payment_id,
            "pi_test_bookstore",
        )

        self.assertIsNotNone(
            self.payment.paid_at
        )

        self.assertEqual(
            self.order.status,
            Order.Status.PROCESSING,
        )

    def test_duplicate_webhook(self):
        """Повторний webhook не змінює платіж."""

        first = self.send_webhook()
        self.assertEqual(first.status_code, 200)

        self.payment.refresh_from_db()

        first_paid_at = self.payment.paid_at

        second = self.send_webhook()
        self.assertEqual(second.status_code, 200)

        self.payment.refresh_from_db()

        self.assertEqual(
            self.payment.paid_at,
            first_paid_at,
        )

        self.assertEqual(
            Payment.objects.count(),
            1,
        )

    def test_invalid_amount(self):
        """Неправильна сума платежу."""

        self.session["amount_total"] = 100

        response = self.send_webhook()

        self.assertEqual(response.status_code, 400)
        self.assert_payment_pending()

    def test_invalid_currency(self):
        """Неправильна валюта."""

        self.session["currency"] = "usd"

        response = self.send_webhook()

        self.assertEqual(response.status_code, 400)
        self.assert_payment_pending()

    def test_invalid_order(self):
        """Неправильний номер замовлення."""

        self.session["metadata"]["order_id"] = "999999"

        response = self.send_webhook()

        self.assertEqual(response.status_code, 400)
        self.assert_payment_pending()

    def test_invalid_signature(self):
        """Підпис не відповідає секретному ключу."""

        response = self.send_webhook(
            valid_signature=False,
        )

        self.assertEqual(response.status_code, 400)
        self.assert_payment_pending()

    def test_missing_signature(self):
        """Webhook без цифрового підпису."""

        response = self.client.post(
            self.url,
            data=json.dumps({"object": "event"}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)
        self.assert_payment_pending()

    def test_unpaid_session(self):
        """Платіж ще не завершено."""

        self.session["payment_status"] = "unpaid"

        response = self.send_webhook()

        self.assertEqual(response.status_code, 200)
        self.assert_payment_pending()

    def test_live_payment_rejected(self):
        """Заборона реальних платежів."""

        self.session["livemode"] = True

        response = self.send_webhook(
            livemode=True,
        )

        self.assertEqual(response.status_code, 400)
        self.assert_payment_pending()

    @override_settings(STRIPE_WEBHOOK_SECRET="")
    def test_missing_webhook_secret(self):
        """Webhook не налаштовано."""

        response = self.send_webhook()

        self.assertEqual(response.status_code, 503)
        self.assert_payment_pending()