from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _

from books.models import Book


class Order(models.Model):
    """Замовлення покупця."""

    class Status(models.TextChoices):
        PENDING = "pending", _("Нове")
        PROCESSING = "processing", _("В обробці")
        COMPLETED = "completed", _("Виконано")
        CANCELLED = "cancelled", _("Скасовано")

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="orders",
        verbose_name=_("Покупець"),
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("Дата створення"),
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_("Дата оновлення"),
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        verbose_name=_("Статус"),
    )

    total_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[
            MinValueValidator(Decimal("0.00"))
        ],
        verbose_name=_("Загальна вартість"),
    )

    class Meta:
        ordering = ["-created_at"]

        verbose_name = _("Замовлення")
        verbose_name_plural = _("Замовлення")

    def __str__(self):
        return gettext(
            "Замовлення №%(number)s"
        ) % {
            "number": self.pk,
        }


class OrderItem(models.Model):
    """Окрема позиція замовлення."""

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name=_("Замовлення"),
    )

    book = models.ForeignKey(
        Book,
        on_delete=models.PROTECT,
        related_name="order_items",
        verbose_name=_("Книга"),
    )

    quantity = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
        verbose_name=_("Кількість"),
    )

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0.00"))
        ],
        verbose_name=_("Ціна на момент покупки"),
    )

    class Meta:
        verbose_name = _("Позиція замовлення")
        verbose_name_plural = _("Позиції замовлення")

    @property
    def total_price(self):
        return self.price * self.quantity

    def __str__(self):
        return gettext(
            "%(title)s — %(quantity)s шт."
        ) % {
            "title": self.book.title,
            "quantity": self.quantity,
        }