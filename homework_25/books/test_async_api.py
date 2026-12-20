from django.test import TestCase
from django.urls import reverse

from factories import BookFactory, CategoryFactory


class AsyncBookApiTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.category = CategoryFactory(
            name="Програмування"
        )

        cls.empty_category = CategoryFactory(
            name="Порожня категорія"
        )

        cls.other_category = CategoryFactory(
            name="Наука"
        )

        cls.python_book = BookFactory(
            title="Python Crash Course",
            author="Alice Example",
            stock=3,
            category=cls.category,
        )

        cls.django_book = BookFactory(
            title="Django for Beginners",
            author="Bob Example",
            stock=0,
            category=cls.category,
        )

        cls.other_book = BookFactory(
            title="History of Science",
            author="Carol Example",
            stock=7,
            category=cls.other_category,
        )

    # ======================================
    # ASYNC BOOK SEARCH
    # ======================================

    async def test_search_by_title(self):
        """Пошук за назвою книги."""

        response = await self.async_client.get(
            reverse("books:book_search"),
            {"q": "python"},
        )

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertEqual(data["count"], 1)

        self.assertEqual(
            data["results"][0]["title"],
            self.python_book.title,
        )

        self.assertTrue(
            data["results"][0]["available"]
        )

    async def test_search_by_author(self):
        """Пошук за автором."""

        response = await self.async_client.get(
            reverse("books:book_search"),
            {"q": "bob"},
        )

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertEqual(data["count"], 1)

        self.assertEqual(
            data["results"][0]["book_id"],
            self.django_book.pk,
        )

        self.assertFalse(
            data["results"][0]["available"]
        )

    async def test_search_no_results(self):
        """Пошук відсутньої книги."""

        response = await self.async_client.get(
            reverse("books:book_search"),
            {"q": "NoSuchBook123"},
        )

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertEqual(data["count"], 0)
        self.assertEqual(data["results"], [])

    async def test_empty_search(self):
        """Пошук без заданого тексту."""

        response = await self.async_client.get(
            reverse("books:book_search")
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.json()["count"],
            3,
        )

    async def test_search_post_not_allowed(self):
        """POST-запит до пошуку заборонений."""

        response = await self.async_client.post(
            reverse("books:book_search"),
            {"q": "Python"},
        )

        self.assertEqual(response.status_code, 405)

    # ======================================
    # ASYNC CATEGORY AVAILABILITY
    # ======================================

    async def test_category_statistics(self):
        """Перевірка статистики категорії."""

        response = await self.async_client.get(
            reverse(
                "books:category_availability",
                args=[self.category.pk],
            )
        )

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertEqual(data["total_books"], 2)
        self.assertEqual(data["available_books"], 1)
        self.assertEqual(data["total_stock"], 3)

    async def test_empty_category(self):
        """Перевірка порожньої категорії."""

        response = await self.async_client.get(
            reverse(
                "books:category_availability",
                args=[self.empty_category.pk],
            )
        )

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertEqual(data["total_books"], 0)
        self.assertEqual(data["available_books"], 0)
        self.assertEqual(data["total_stock"], 0)

    async def test_category_not_found(self):
        """Перевірка неіснуючої категорії."""

        response = await self.async_client.get(
            reverse(
                "books:category_availability",
                args=[999999],
            )
        )

        self.assertEqual(response.status_code, 404)

    async def test_category_post_not_allowed(self):
        """POST-запит до статистики заборонений."""

        response = await self.async_client.post(
            reverse(
                "books:category_availability",
                args=[self.category.pk],
            )
        )

        self.assertEqual(response.status_code, 405)
