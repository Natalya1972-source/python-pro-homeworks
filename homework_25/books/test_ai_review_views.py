from unittest.mock import patch

import pytest
from django.http import HttpResponse

from books.views import BookStatsView


pytestmark = pytest.mark.django_db


def test_book_statistics(
    rf,
    user_factory,
    category_factory,
    book_factory,
):
    # Generated with AI, reviewed and modified

    first_category = category_factory()
    second_category = category_factory()

    book_factory(category=first_category, stock=3)
    book_factory(category=first_category, stock=0)
    book_factory(category=second_category, stock=7)

    request = rf.get("/stats/")
    request.user = user_factory()

    with patch(
        "books.views.render",
        return_value=HttpResponse("OK"),
    ) as mock_render:

        response = BookStatsView.as_view()(request)

    context = mock_render.call_args.args[2]

    assert response.status_code == 200
    assert context["total_books"] == 3
    assert context["total_categories"] == 2
    assert context["total_stock"] == 10
    assert context["out_of_stock"] == 1


def test_empty_book_statistics(
    rf,
    user_factory,
):
    # Generated with AI, reviewed and modified

    request = rf.get("/stats/")
    request.user = user_factory()

    with patch(
        "books.views.render",
        return_value=HttpResponse("OK"),
    ) as mock_render:

        response = BookStatsView.as_view()(request)

    context = mock_render.call_args.args[2]

    assert response.status_code == 200
    assert context["total_books"] == 0
    assert context["total_categories"] == 0
    assert context["total_stock"] == 0
    assert context["out_of_stock"] == 0


def test_book_statistics_query_count(
    rf,
    user_factory,
    book_factory,
    django_assert_num_queries,
):
    # Generated with AI, reviewed and modified

    book_factory(stock=5)

    request = rf.get("/stats/")
    request.user = user_factory()

    with patch(
        "books.views.render",
        return_value=HttpResponse("OK"),
    ):
        with django_assert_num_queries(2):
            response = BookStatsView.as_view()(request)

    assert response.status_code == 200
