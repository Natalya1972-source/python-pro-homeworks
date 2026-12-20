from django.contrib import admin

from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    """Позиції всередині замовлення."""

    model = OrderItem

    extra = 0

    fields = (
        "book",
        "quantity",
        "price",
        "get_total_price",
    )

    readonly_fields = fields

    can_delete = False

    @admin.display(description="Загальна вартість")
    def get_total_price(self, obj):
        return obj.total_price

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """Управління замовленнями."""

    list_display = (
        "id",
        "customer",
        "created_at",
        "status",
        "total_price",
    )

    list_filter = (
        "status",
        "created_at",
    )

    search_fields = (
        "customer__username",
        "customer__email",
    )

    list_editable = (
        "status",
    )

    readonly_fields = (
        "customer",
        "created_at",
        "updated_at",
        "total_price",
    )

    ordering = ("-created_at",)

    list_per_page = 20

    list_select_related = ("customer",)

    inlines = [OrderItemInline]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
