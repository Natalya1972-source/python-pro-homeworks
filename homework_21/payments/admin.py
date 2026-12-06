from django.contrib import admin

from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    """Адміністративна панель платежів."""

    list_display = (
        "id",
        "order",
        "get_customer",
        "amount",
        "currency",
        "status",
        "created_at",
        "paid_at",
    )

    list_filter = (
        "status",
        "currency",
        "created_at",
    )

    search_fields = (
        "order__id",
        "order__customer__username",
        "order__customer__email",
        "stripe_session_id",
        "stripe_payment_id",
    )

    readonly_fields = (
        "order",
        "amount",
        "currency",
        "status",
        "stripe_session_id",
        "stripe_payment_id",
        "created_at",
        "updated_at",
        "paid_at",
    )

    list_select_related = (
        "order",
        "order__customer",
    )

    ordering = ("-created_at",)

    list_per_page = 20

    @admin.display(
        description="Покупець",
        ordering="order__customer__username",
    )
    def get_customer(self, obj):
        return obj.order.customer.username

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
