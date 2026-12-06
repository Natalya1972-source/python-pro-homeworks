from django.core.cache import cache

from .models import Book, Category


# Час зберігання кешу — 60 секунд

CACHE_TIMEOUT = 60

CATEGORIES_CACHE_KEY = "bookstore:categories:v1"

LATEST_BOOKS_CACHE_KEY = "bookstore:latest_books:v1"


def get_cached_categories():
    """Отримання категорій книг через Redis."""

    categories = cache.get(CATEGORIES_CACHE_KEY)

    if categories is None:

        categories = list(
            Category.objects.order_by("name")
        )

        cache.set(
            CATEGORIES_CACHE_KEY,
            categories,
            CACHE_TIMEOUT,
        )

    return categories


def get_cached_latest_books():
    """Отримання останніх шести книг."""

    book_ids = cache.get(LATEST_BOOKS_CACHE_KEY)

    if book_ids is None:

        book_ids = list(
            Book.objects.order_by("-pk")
            .values_list("pk", flat=True)[:6]
        )

        cache.set(
            LATEST_BOOKS_CACHE_KEY,
            book_ids,
            CACHE_TIMEOUT,
        )

    # Ціни та залишки отримуємо з бази даних

    return Book.objects.filter(
        pk__in=book_ids
    ).select_related(
        "category"
    ).order_by("-pk")


def clear_books_cache():
    """Очищення кешу книжкового каталогу."""

    cache.delete_many([
        CATEGORIES_CACHE_KEY,
        LATEST_BOOKS_CACHE_KEY,
    ])
