import pytest

from django.urls import reverse


pytestmark = pytest.mark.integration

@pytest.mark.django_db
def test_order_list_requires_login(client):
    """Гість перенаправляється на сторінку входу."""

    url = reverse("orders:list")

    response = client.get(url)

    assert response.status_code == 302
    assert response.url.startswith(reverse("login"))


@pytest.mark.django_db
def test_order_list_view(
    client,
    user_factory,
    order_factory,
):
    """Авторизований покупець бачить свої замовлення."""

    user = user_factory()

    order = order_factory(customer=user)

    client.force_login(user)

    response = client.get(
        reverse("orders:list")
    )

    detail_url = reverse(
        "orders:detail",
        args=[order.pk],
    )

    assert response.status_code == 200
    assert detail_url in response.content.decode()


@pytest.mark.django_db
def test_order_detail_view(
    client,
    user_factory,
    order_factory,
    order_item_factory,
):
    """Покупець може переглянути власне замовлення."""

    user = user_factory()

    order = order_factory(customer=user)

    item = order_item_factory(order=order)

    client.force_login(user)

    url = reverse(
        "orders:detail",
        args=[order.pk],
    )

    response = client.get(url)

    assert response.status_code == 200
    assert item.book.title in response.content.decode()


@pytest.mark.django_db
def test_other_customer_order(
    client,
    user_factory,
    order_factory,
):
    """Покупець не має доступу до чужого замовлення."""

    customer = user_factory()

    another_customer = user_factory()

    order = order_factory(customer=customer)

    client.force_login(another_customer)

    url = reverse(
        "orders:detail",
        args=[order.pk],
    )

    response = client.get(url)

    assert response.status_code in (403, 404)


@pytest.mark.django_db
def test_order_not_found(client, user_factory):
    """Перевірка неіснуючого замовлення."""

    user = user_factory()

    client.force_login(user)

    url = reverse(
        "orders:detail",
        args=[999999],
    )

    response = client.get(url)

    assert response.status_code == 404
