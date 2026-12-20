import pytest

from django.conf import settings
from django.urls import reverse
from django.utils.translation import gettext, override


# ======================================
# TRANSLATION TESTS
# ======================================

@pytest.mark.parametrize(
    "language, expected",
    [
        ("uk", "Категорія"),
        ("en", "Category"),
    ],
)
def test_category_translation(language, expected):
    """Перевірка перекладу слова Категорія."""

    with override(language):

        assert gettext("Категорія") == expected


# ======================================
# PAGE LANGUAGE TESTS
# ======================================

@pytest.mark.django_db
@pytest.mark.parametrize(
    "language, expected",
    [
        ("uk", "Категорія"),
        ("en", "Category"),
    ],
)
def test_book_detail_language(
    client,
    book_factory,
    language,
    expected,
):
    """Перевірка мови сторінки книги."""

    book = book_factory()

    url = reverse(
        "books:book_detail",
        args=[book.pk],
    )

    response = client.get(
        url,
        HTTP_ACCEPT_LANGUAGE=language,
    )

    content = response.content.decode()

    assert response.status_code == 200
    assert response.headers["Content-Language"] == language
    assert expected in content
    assert book.title in content


# ======================================
# LANGUAGE SWITCHING TESTS
# ======================================

@pytest.mark.django_db
@pytest.mark.parametrize(
    "language",
    ["uk", "en"],
)
def test_change_language(
    client,
    book_factory,
    language,
):
    """Перевірка перемикання мови."""

    book = book_factory()

    detail_url = reverse(
        "books:book_detail",
        args=[book.pk],
    )

    response = client.post(
        reverse("set_language"),
        {
            "language": language,
            "next": detail_url,
        },
    )

    assert response.status_code == 302

    assert (
        response.cookies[
            settings.LANGUAGE_COOKIE_NAME
        ].value == language
    )

    page_response = client.get(detail_url)

    assert page_response.status_code == 200

    assert (
        page_response.headers["Content-Language"]
        == language
    )
