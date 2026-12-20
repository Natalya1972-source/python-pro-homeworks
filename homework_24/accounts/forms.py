from django.contrib.auth.forms import UserCreationForm
from django.utils.translation import gettext_lazy as _

from .models import CustomUser


class CustomUserCreationForm(UserCreationForm):

    class Meta:
        model = CustomUser

        fields = (
            "username",
            "email",
            "first_name",
            "last_name",
            "password1",
            "password2",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["username"].label = _(
            "Ім'я користувача"
        )

        self.fields["email"].label = _(
            "Електронна пошта"
        )

        self.fields["first_name"].label = _(
            "Ім'я"
        )

        self.fields["last_name"].label = _(
            "Прізвище"
        )

        self.fields["password1"].label = _(
            "Пароль"
        )

        self.fields["password2"].label = _(
            "Підтвердження пароля"
        )