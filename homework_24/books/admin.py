from django.contrib import admin
from django.utils.html import format_html

from .models import Book, Category


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "name",
        "slug",
    )

    prepopulated_fields = {
        "slug": ("name",),
    }

    search_fields = ("name",)


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "cover_preview",
        "title",
        "author",
        "category",
        "price",
        "stock",
    )

    list_display_links = (
        "id",
        "title",
    )

    list_filter = ("category",)

    search_fields = (
        "title",
        "author",
    )

    list_editable = (
        "price",
        "stock",
    )

    list_per_page = 30

    list_select_related = ("category",)

    readonly_fields = ("cover_preview",)

    fields = (
        "title",
        "author",
        "category",
        "description",
        "price",
        "stock",
        "cover",
        "cover_preview",
    )

    @admin.display(description="Обкладинка")
    def cover_preview(self, obj):

        if obj.cover:
            return format_html(
                '<img src="{}" width="70" '
                'style="border-radius: 5px;" />',
                obj.cover.url,
            )

        return "Немає обкладинки"
