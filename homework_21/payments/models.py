from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models

from orders.models import Order


class Payment(models.Model):
    """Платіж за замовлення."""

    class Status(models.TextChoices):
        PENDING = "pending", "Очікується оплата"
        PAID = "paid", "Оплачено"
        FAILED = "failed", "Помилка оплати"
        CANCELLED = "cancelled", "Скасовано"
        REFUNDED = "refunded", "Кошти повернено"

    class Provider(models.TextChoices):
        STRIPE = "stripe", "Stripe"
        DEMO = "demo", "Навчальна симуляція"

    order = models.ForeignKey(
        Order,
        on_delete=models.PROTECT,
        related_name="payments",
        verbose_name="Замовлення",
    )

    provider = models.CharField(
        max_length=20,
        choices=Provider.choices,
        default=Provider.STRIPE,
        verbose_name="Платіжна система",
    )

    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0.01"))
        ],
        verbose_name="Сума платежу",
    )

    currency = models.CharField(
        max_length=3,
        default="uah",
        verbose_name="Валюта",
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        verbose_name="Статус платежу",
    )

    stripe_session_id = models.CharField(
        max_length=255,
        unique=True,
        blank=True,
        null=True,
        verbose_name="Stripe Session ID",
    )

    stripe_payment_id = models.CharField(
        max_length=255,
        unique=True,
        blank=True,
        null=True,
        verbose_name="Stripe Payment ID",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата створення",
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Дата оновлення",
    )

    paid_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name="Дата оплати",
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Платіж"
        verbose_name_plural = "Платежі"

        constraints = [
            models.UniqueConstraint(
                fields=["order"],
                condition=models.Q(status="paid"),
                name="unique_paid_payment_per_order",
            ),
        ]

    def __str__(self):
        return (
            f"Платіж №{self.pk} — "
            f"{self.amount} "
            f"{self.currency.upper()} "
            f"({self.get_provider_display()})"
        )
