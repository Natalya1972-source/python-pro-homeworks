from django import forms
from django.utils.translation import gettext_lazy as _

from .models import Book


class BookForm(forms.ModelForm):

    class Meta:
        model = Book

        fields = [
            "title",
            "author",
            "price",
            "description",
            "stock",
            "category",
        ]

        labels = {
            "title": _("Назва книги"),
            "author": _("Автор"),
            "price": _("Ціна"),
            "description": _("Опис книги"),
            "stock": _("Кількість на складі"),
            "category": _("Категорія"),
        }

        widgets = {
            "description": forms.Textarea(
                attrs={
                    "rows": 5,
                    "placeholder": _(
                        "Введіть опис книги"
                    ),
                }
            ),

            "title": forms.TextInput(
                attrs={
                    "placeholder": _("Назва книги"),
                }
            ),
        }

    def clean_price(self):

        price = self.cleaned_data.get("price")

        if price is not None and price <= 0:
            raise forms.ValidationError(
                _("Ціна повинна бути більшою за 0.")
            )

        return price

