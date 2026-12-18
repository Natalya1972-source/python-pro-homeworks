from django.urls import path

from . import views
from . import async_views


app_name = "books"


urlpatterns = [

    # Головна сторінка

    path(
        "",
        views.home,
        name="home",
    ),

    # Каталог книг

    path(
        "catalog/",
        views.BookListView.as_view(),
        name="book_list",
    ),

    # Додавання книги

    path(
        "books/add/",
        views.BookCreateView.as_view(),
        name="add_book",
    ),

    # Детальна інформація про книгу

    path(
        "books/<int:pk>/",
        views.BookDetailView.as_view(),
        name="book_detail",
    ),

    # Редагування книги

    path(
        "books/<int:pk>/edit/",
        views.BookUpdateView.as_view(),
        name="book_edit",
    ),

    # Видалення книги

    path(
        "books/<int:pk>/delete/",
        views.BookDeleteView.as_view(),
        name="book_delete",
    ),

    # Статистика

    path(
        "stats/",
        views.BookStatsView.as_view(),
        name="book_stats",
    ),

    # Асинхронна перевірка наявності книги

    path(
        "api/books/<int:pk>/availability/",
        async_views.book_availability,
        name="book_availability",
    ),
]
