from django.http import JsonResponse
from django.views.decorators.http import require_GET
from django.views.decorators.cache import never_cache

from .models import Book


@never_cache
@require_GET
async def book_availability(request, pk):
    """
    Асинхронна перевірка наявності книги.
    """

    try:

        book = await Book.objects.aget(pk=pk)

    except Book.DoesNotExist:

        return JsonResponse(
            {
                "error": "Книгу не знайдено",
            },
            status=404,
            json_dumps_params={
                "ensure_ascii": False,
            },
        )

    return JsonResponse(
        {
            "book_id": book.pk,
            "title": book.title,
            "stock": book.stock,
            "available": book.stock > 0,
        },
        json_dumps_params={
            "ensure_ascii": False,
        },
    )
