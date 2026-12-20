from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _

from orders.models import Order


class Payment(models.Model):
    """Платіж за замовлення."""

    class Status(models.TextChoices):
        PENDING = "pending", _("Очікується оплата")
        PAID = "paid", _("Оплачено")
        FAILED = "failed", _("Помилка оплати")
        CANCELLED = "cancelled", _("Скасовано")
        REFUNDED = "refunded", _("Кошти повернено")

    class Provider(models.TextChoices):
        STRIPE = "stripe", "Stripe"
        DEMO = "demo", _("Навчальна симуляція")

    order = models.ForeignKey(
        Order,
        on_delete=models.PROTECT,
        related_name="payments",
        verbose_name=_("Замовлення"),
    )

    provider = models.CharField(
        max_length=20,
        choices=Provider.choices,
        default=Provider.STRIPE,
        verbose_name=_("Платіжна система"),
    )

    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0.01"))
        ],
        verbose_name=_("Сума платежу"),
    )

    currency = models.CharField(
        max_length=3,
        default="uah",
        verbose_name=_("Валюта"),
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        verbose_name=_("Статус платежу"),
    )

    stripe_session_id = models.CharField(
        max_length=255,
        unique=True,
        blank=True,
        null=True,
        verbose_name=_("Ідентифікатор сесії Stripe"),
    )

    stripe_payment_id = models.CharField(
        max_length=255,
        unique=True,
        blank=True,
        null=True,
        verbose_name=_("Ідентифікатор платежу Stripe"),
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("Дата створення"),
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_("Дата оновлення"),
    )

    paid_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_("Дата оплати"),
    )

    class Meta:
        ordering = ["-created_at"]

        verbose_name = _("Платіж")
        verbose_name_plural = _("Платежі")

        constraints = [
            models.UniqueConstraint(
                fields=["order"],
                condition=models.Q(status="paid"),
                name="unique_paid_payment_per_order",
            ),
        ]

    def __str__(self):
        return gettext(
            "Платіж №%(number)s — "
            "%(amount)s %(currency)s (%(provider)s)"
        ) % {
            "number": self.pk,
            "amount": self.amount,
            "currency": self.currency.upper(),
            "provider": self.get_provider_display(),
        }