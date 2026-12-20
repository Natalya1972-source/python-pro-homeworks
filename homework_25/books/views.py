import logging

from django.contrib.auth.mixins import (
    LoginRequiredMixin,
    PermissionRequiredMixin,
)
from django.db.models import Count, Q, Sum
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from .forms import BookForm
from .models import Book, Category

from .cache_services import (
    get_cached_categories,
    get_cached_latest_books,
)


logger = logging.getLogger(__name__)


# ======================================
# ГОЛОВНА СТОРІНКА
# ======================================

def home(request):
    """Відображає головну сторінку магазину.

    Отримує категорії та останні книги
    через сервіси кешування.
    """

    logger.info(
        "Користувач відкрив головну сторінку"
    )

    categories = get_cached_categories()

    books = get_cached_latest_books()

    return render(
        request,
        "books/home.html",
        {
            "categories": categories,
            "books": books,
        },
    )


# ======================================
# КАТАЛОГ КНИГ
# ======================================

class BookListView(ListView):
    """Відображає каталог книг із пошуком,
    фільтрацією та пагінацією.
    """

    model = Book
    template_name = "books/book_list.html"
    context_object_name = "books"
    paginate_by = 6

    def get_queryset(self):
        """Формує відфільтрований список книг
        із завантаженими категоріями.
        """

        logger.info(
            "Користувач відкрив каталог книг"
        )

        books = (
            Book.objects
            .select_related("category")
            .order_by("-pk")
        )

        category_slug = self.request.GET.get(
            "category"
        )

        query = self.request.GET.get("q")

        if category_slug:

            books = books.filter(
                category__slug=category_slug
            )

        if query:

            query = query.strip()

            if query:

                books = books.filter(
                    Q(title__icontains=query)
                    | Q(author__icontains=query)
                    | Q(description__icontains=query)
                )

        return books

    def get_context_data(self, **kwargs):
        """Додає категорії та параметри
        пошуку до контексту шаблону.
        """

        context = super().get_context_data(
            **kwargs
        )

        context["categories"] = (
            get_cached_categories()
        )

        context["query"] = self.request.GET.get(
            "q",
            "",
        )

        context["selected_category"] = (
            self.request.GET.get(
                "category",
                "",
            )
        )

        return context


# ======================================
# ДЕТАЛЬНА ІНФОРМАЦІЯ ПРО КНИГУ
# ======================================

class BookDetailView(DetailView):
    """Відображає детальну інформацію
    про вибрану книгу.
    """

    model = Book
    template_name = "books/book_detail.html"
    context_object_name = "book"

    def get_queryset(self):
        """Завантажує книгу разом із категорією."""

        return (
            Book.objects
            .select_related("category")
        )


# ======================================
# ДОДАВАННЯ КНИГИ
# ======================================

class BookCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    CreateView,
):
    """Створює книгу за наявності
    відповідного дозволу користувача.
    """

    model = Book
    form_class = BookForm
    template_name = "books/add_book.html"

    success_url = reverse_lazy(
        "books:book_list"
    )

    permission_required = "books.add_book"
    raise_exception = True

    def form_valid(self, form):
        """Зберігає книгу та журналює
        дію користувача.
        """

        logger.info(
            "Користувач %s додав книгу: %s",
            self.request.user.username,
            form.instance.title,
        )

        return super().form_valid(form)


# ======================================
# РЕДАГУВАННЯ КНИГИ
# ======================================

class BookUpdateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    UpdateView,
):
    """Редагує книгу за наявності
    дозволу на зміну.
    """

    model = Book
    form_class = BookForm
    template_name = "books/edit_book.html"

    success_url = reverse_lazy(
        "books:book_list"
    )

    permission_required = "books.change_book"
    raise_exception = True

    def form_valid(self, form):
        """Зберігає зміни та журналює
        редагування книги.
        """

        logger.info(
            "Користувач %s відредагував книгу: %s",
            self.request.user.username,
            form.instance.title,
        )

        return super().form_valid(form)


# ======================================
# ВИДАЛЕННЯ КНИГИ
# ======================================

class BookDeleteView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DeleteView,
):
    """Відображає підтвердження видалення
    та видаляє книгу за наявності дозволу.
    """

    model = Book

    template_name = (
        "books/book_confirm_delete.html"
    )

    success_url = reverse_lazy(
        "books:book_list"
    )

    permission_required = "books.delete_book"
    raise_exception = True

    def form_valid(self, form):
        """Журналює дію та виконує
        видалення книги.
        """

        logger.info(
            "Користувач %s видалив книгу: %s",
            self.request.user.username,
            self.object.title,
        )

        return super().form_valid(form)


# ======================================
# СТАТИСТИКА КНИЖКОВОГО МАГАЗИНУ
# ======================================

class BookStatsView(
    LoginRequiredMixin,
    View,
):
    """Відображає статистику магазину
    для авторизованого користувача.
    """

    def get(self, request):
        """Обчислює статистику за допомогою
        двох SQL-запитів та повертає HTML.
        """

        logger.info(
            "Користувач %s відкрив статистику",
            request.user.username,
        )

        # AI-assisted optimization:
        # об'єднуємо три агрегації в один запит.

        statistics = Book.objects.aggregate(
            total_books=Count("pk"),

            total_stock=Sum(
                "stock",
                default=0,
            ),

            out_of_stock=Count(
                "pk",
                filter=Q(stock=0),
            ),
        )

        total_categories = (
            Category.objects.count()
        )

        return render(
            request,
            "books/stats.html",
            {
                **statistics,
                "total_categories": total_categories,
            },
        )
