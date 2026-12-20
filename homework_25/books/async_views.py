from django.db.models import Count, Q, Sum
from django.http import JsonResponse
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET

from .models import Book, Category


# ======================================
# ASYNC VIEW 1 — BOOK AVAILABILITY
# ======================================

@never_cache
@require_GET
async def book_availability(request, pk):
    """Асинхронно повертає інформацію про наявність книги.

    Використовує асинхронний ORM-запит і повертає JSON
    з назвою, залишком та ознакою доступності книги.
    Якщо книгу не знайдено, повертає HTTP 404.
    """

    try:
        book = await Book.objects.aget(pk=pk)

    except Book.DoesNotExist:

        return JsonResponse(
            {
                "error": _("Книгу не знайдено"),
            },
            status=404,
            json_dumps_params={"ensure_ascii": False},
        )

    return JsonResponse(
        {
            "book_id": book.pk,
            "title": book.title,
            "stock": book.stock,
            "available": book.stock > 0,
        },
        json_dumps_params={"ensure_ascii": False},
    )


# ======================================
# ASYNC VIEW 2 — BOOK SEARCH
# ======================================

@never_cache
@require_GET
async def book_search(request):
    """Виконує асинхронний пошук книг за назвою або автором.

    Приймає параметр q, сортує результати за назвою
    та повертає до 50 знайдених книг у форматі JSON.
    """

    query = request.GET.get("q", "").strip()

    queryset = Book.objects.all()

    if query:

        queryset = queryset.filter(
            Q(title__icontains=query)
            | Q(author__icontains=query)
        )

    queryset = queryset.order_by(
        "title",
        "pk",
    )[:50]

    results = []

    async for book in queryset:

        results.append(
            {
                "book_id": book.pk,
                "title": book.title,
                "author": book.author,
                "price": str(book.price),
                "stock": book.stock,
                "available": book.stock > 0,
            }
        )

    return JsonResponse(
        {
            "query": query,
            "count": len(results),
            "results": results,
        },
        json_dumps_params={"ensure_ascii": False},
    )


# ======================================
# ASYNC VIEW 3 — CATEGORY AVAILABILITY
# ======================================

@never_cache
@require_GET
async def category_availability(request, pk):
    """Асинхронно повертає статистику категорії книг.

    Обчислює загальну кількість книг, кількість доступних
    позицій та сумарний залишок через асинхронну агрегацію.
    Для відсутньої категорії повертає HTTP 404.
    """

    try:

        category = await Category.objects.aget(
            pk=pk
        )

    except Category.DoesNotExist:

        return JsonResponse(
            {
                "error": _("Категорію не знайдено"),
            },
            status=404,
            json_dumps_params={"ensure_ascii": False},
        )

    statistics = await Book.objects.filter(
        category_id=category.pk,
    ).aaggregate(

        total_books=Count("pk"),

        available_books=Count(
            "pk",
            filter=Q(stock__gt=0),
        ),

        total_stock=Sum(
            "stock",
            default=0,
        ),
    )

    return JsonResponse(
        {
            "category_id": category.pk,
            "category_name": category.name,

            "total_books": statistics["total_books"],

            "available_books": (
                statistics["available_books"]
            ),

            "total_stock": statistics["total_stock"],
        },
        json_dumps_params={"ensure_ascii": False},
    )
