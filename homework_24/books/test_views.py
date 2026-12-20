import pytest

from django.urls import reverse


pytestmark = pytest.mark.integration

@pytest.mark.django_db
def test_book_list_view(client, book_factory):
    """Перевірка відкриття каталогу книг."""

    book = book_factory()

    url = reverse("books:book_list")

    response = client.get(url)

    assert response.status_code == 200
    assert book.title in response.content.decode()


@pytest.mark.django_db
def test_book_detail_view(client, book_factory):
    """Перевірка сторінки окремої книги."""

    book = book_factory()

    url = reverse(
        "books:book_detail",
        args=[book.pk],
    )

    response = client.get(url)

    content = response.content.decode()

    assert response.status_code == 200
    assert book.title in content
    assert book.author in content
    assert book.description in content


@pytest.mark.django_db
def test_book_not_found(client):
    """Перевірка неіснуючої книги."""

    url = reverse(
        "books:book_detail",
        args=[999999],
    )

    response = client.get(url)

    assert response.status_code == 404
