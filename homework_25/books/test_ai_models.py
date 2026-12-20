from decimal import Decimal

import pytest

from django.core.exceptions import ValidationError


pytestmark = [
    pytest.mark.django_db,
    pytest.mark.unit,
]


@pytest.mark.parametrize(
    "field, value",
    [
        ("title", ""),
        ("title", "A" * 201),
        ("author", "A" * 151),
        ("description", ""),
        ("stock", -1),
        ("price", Decimal("10.999")),
        ("price", Decimal("100000000.00")),
    ],
)
def test_book_field_validation(
    book_factory,
    field,
    value,
):
    # Generated with AI, reviewed and modified

    book = book_factory()

    setattr(book, field, value)

    with pytest.raises(ValidationError) as error:
        book.full_clean()

    assert field in error.value.message_dict


def test_valid_book_without_cover(book_factory):
    # Generated with AI, reviewed and modified

    book = book_factory(
        title="Python для початківців",
        author="Тестовий автор",
        price=Decimal("0.01"),
        stock=0,
        cover=None,
    )

    book.full_clean()

    book.refresh_from_db()

    assert not book.cover
    assert book.stock == 0
    assert book.price == Decimal("0.01")
    assert str(book) == (
        "Python для початківців — Тестовий автор"
    )


def test_category_reverse_relationship(
    category_factory,
    book_factory,
):
    # Generated with AI, reviewed and modified

    category = category_factory()

    first_book = book_factory(category=category)
    second_book = book_factory(category=category)

    book_ids = set(
        category.books.values_list("pk", flat=True)
    )

    assert book_ids == {
        first_book.pk,
        second_book.pk,
    }
