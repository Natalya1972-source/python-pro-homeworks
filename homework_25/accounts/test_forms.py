import pytest

from accounts.forms import CustomUserCreationForm


pytestmark = pytest.mark.django_db


@pytest.fixture
def valid_user_data():
    """Коректні дані для реєстрації."""

    return {
        "username": "new_reader",
        "email": "reader@example.com",
        "first_name": "Наталія",
        "last_name": "Тестова",
        "password1": "Zp9!rL8#vQ2@w",
        "password2": "Zp9!rL8#vQ2@w",
    }


def test_valid_registration_form(valid_user_data):
    """Успішна реєстрація користувача."""

    form = CustomUserCreationForm(
        data=valid_user_data
    )

    assert form.is_valid(), form.errors

    user = form.save()

    assert user.pk is not None
    assert user.username == "new_reader"
    assert user.email == "reader@example.com"

    assert user.check_password(
        valid_user_data["password1"]
    )


def test_password_mismatch(valid_user_data):
    """Паролі не збігаються."""

    valid_user_data["password2"] = "DifferentPassword!"

    form = CustomUserCreationForm(
        data=valid_user_data
    )

    assert not form.is_valid()
    assert "password2" in form.errors


def test_short_password(valid_user_data):
    """Занадто короткий пароль."""

    valid_user_data["password1"] = "Ab1!"
    valid_user_data["password2"] = "Ab1!"

    form = CustomUserCreationForm(
        data=valid_user_data
    )

    assert not form.is_valid()
    assert "password2" in form.errors


def test_duplicate_username(
    valid_user_data,
    user_factory,
):
    """Ім'я користувача вже існує."""

    user_factory(
        username=valid_user_data["username"]
    )

    form = CustomUserCreationForm(
        data=valid_user_data
    )

    assert not form.is_valid()
    assert "username" in form.errors


def test_invalid_email(valid_user_data):
    """Некоректна електронна пошта."""

    valid_user_data["email"] = "incorrect-email"

    form = CustomUserCreationForm(
        data=valid_user_data
    )

    assert not form.is_valid()
    assert "email" in form.errors
