from decimal import Decimal

import factory

from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password

from books.models import Book, Category
from orders.models import Order, OrderItem


# ======================================
# USER FACTORY
# ======================================

class UserFactory(factory.django.DjangoModelFactory):

    class Meta:
        model = get_user_model()

    username = factory.Sequence(
        lambda n: f"testuser{n}"
    )

    email = factory.LazyAttribute(
        lambda obj: f"{obj.username}@example.com"
    )

    password = factory.LazyFunction(
        lambda: make_password("TestPassword123!")
    )


# ======================================
# CATEGORY FACTORY
# ======================================

class CategoryFactory(factory.django.DjangoModelFactory):

    class Meta:
        model = Category

    name = factory.Sequence(
        lambda n: f"Категорія {n}"
    )

    slug = factory.Sequence(
        lambda n: f"category-{n}"
    )


# ======================================
# BOOK FACTORY
# ======================================

class BookFactory(factory.django.DjangoModelFactory):

    class Meta:
        model = Book

    title = factory.Sequence(
        lambda n: f"Тестова книга {n}"
    )

    author = "Тестовий автор"

    description = "Опис тестової книги"

    price = Decimal("500.00")

    stock = 10

    category = factory.SubFactory(CategoryFactory)


# ======================================
# ORDER FACTORY
# ======================================

class OrderFactory(factory.django.DjangoModelFactory):

    class Meta:
        model = Order

    customer = factory.SubFactory(UserFactory)

    status = Order.Status.PENDING

    total_price = Decimal("1000.00")


# ======================================
# ORDER ITEM FACTORY
# ======================================

class OrderItemFactory(factory.django.DjangoModelFactory):

    class Meta:
        model = OrderItem

    order = factory.SubFactory(OrderFactory)

    book = factory.SubFactory(BookFactory)

    quantity = 2

    price = factory.SelfAttribute("book.price")
