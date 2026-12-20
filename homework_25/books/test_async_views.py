from decimal import Decimal

from django.test import TestCase
from django.test import override_settings
from django.urls import reverse

from .models import Book, Category


@override_settings(
    CACHES={
        "default": {
            "BACKEND": (
                "django.core.cache.backends.locmem."
                "LocMemCache"
            ),
        },
    },
)
class AsyncBookAvailabilityTests(TestCase):

    def setUp(self):

        # Створюємо тестову категорію.

        self.category = Category.objects.create(

            name="Програмування",

            slug="programming",

        )


        # Створюємо книгу в наявності.

        self.book = Book.objects.create(

            title="Python Test Book",

            author="Test Author",

            description="Тестова книга",

            price=Decimal("490.00"),

            stock=5,

            category=self.category,

        )


        # Створюємо книгу без залишку.

        self.empty_book = Book.objects.create(

            title="Unavailable Book",

            author="Test Author",

            description="Книга відсутня",

            price=Decimal("350.00"),

            stock=0,

            category=self.category,

        )


    async def test_available_book(self):
        """Асинхронна перевірка наявної книги."""

        url = reverse(

            "books:book_availability",

            kwargs={
                "pk": self.book.pk,
            },

        )

        response = await self.async_client.get(url)

        self.assertEqual(
            response.status_code,
            200,
        )

        data = response.json()

        self.assertEqual(
            data["book_id"],
            self.book.pk,
        )

        self.assertEqual(
            data["title"],
            "Python Test Book",
        )

        self.assertEqual(
            data["stock"],
            5,
        )

        self.assertTrue(
            data["available"],
        )


    async def test_unavailable_book(self):
        """Перевірка книги без залишку."""

        url = reverse(

            "books:book_availability",

            kwargs={
                "pk": self.empty_book.pk,
            },

        )

        response = await self.async_client.get(url)

        self.assertEqual(
            response.status_code,
            200,
        )

        data = response.json()

        self.assertEqual(
            data["stock"],
            0,
        )

        self.assertFalse(
            data["available"],
        )


    async def test_book_not_found(self):
        """Перевірка неіснуючої книги."""

        url = reverse(

            "books:book_availability",

            kwargs={
                "pk": 999999,
            },

        )

        response = await self.async_client.get(url)

        self.assertEqual(
            response.status_code,
            404,
        )

        self.assertIn(
            "error",
            response.json(),
        )


    async def test_post_not_allowed(self):
        """Асинхронний API дозволяє тільки GET."""

        url = reverse(

            "books:book_availability",

            kwargs={
                "pk": self.book.pk,
            },

        )

        response = await self.async_client.post(url)

        self.assertEqual(
            response.status_code,
            405,
        )
