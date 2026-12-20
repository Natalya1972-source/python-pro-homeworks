import pytest

from factories import (
    UserFactory,
    CategoryFactory,
    BookFactory,
    OrderFactory,
    OrderItemFactory,
)


@pytest.fixture
def user_factory():
    return UserFactory


@pytest.fixture
def category_factory():
    return CategoryFactory


@pytest.fixture
def book_factory():
    return BookFactory


@pytest.fixture
def order_factory():
    return OrderFactory


@pytest.fixture
def order_item_factory():
    return OrderItemFactory

