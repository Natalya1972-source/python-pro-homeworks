from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

import debug_toolbar


urlpatterns = [

    # Адміністративна панель
    path("admin/", admin.site.urls),

    # Реєстрація користувачів
    path("accounts/", include("accounts.urls")),

    # Авторизація та вихід
    path("accounts/", include("django.contrib.auth.urls")),

    # Кошик
    path("cart/", include("cart.urls")),

    # Замовлення
    path("orders/", include("orders.urls")),

    # Каталог книг та головна сторінка
    path("", include("books.urls")),
]


# Налаштування для режиму розробки
if settings.DEBUG:

    # Django Debug Toolbar
    urlpatterns += [
        path("__debug__/", include(debug_toolbar.urls)),
    ]

    # Завантажені зображення та обкладинки книг
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )
