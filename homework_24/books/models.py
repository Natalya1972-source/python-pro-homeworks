from django.db import models
from django.utils.translation import gettext_lazy as _


class Category(models.Model):
    """Категорія книг."""

    name = models.CharField(
        max_length=100,
        verbose_name=_("Назва категорії"),
    )

    slug = models.SlugField(
        max_length=100,
        unique=True,
        verbose_name=_("URL-ідентифікатор"),
    )

    class Meta:
        verbose_name = _("Категорія")
        verbose_name_plural = _("Категорії")

    def __str__(self):
        return self.name


class Book(models.Model):
    """Книга інтернет-магазину."""

    title = models.CharField(
        max_length=200,
        verbose_name=_("Назва книги"),
    )

    author = models.CharField(
        max_length=150,
        verbose_name=_("Автор"),
    )

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name=_("Ціна"),
    )

    description = models.TextField(
        verbose_name=_("Опис книги"),
    )

    stock = models.PositiveIntegerField(
        default=0,
        verbose_name=_("Кількість на складі"),
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name="books",
        verbose_name=_("Категорія"),
    )

    cover = models.ImageField(
        upload_to="books/covers/",
        blank=True,
        null=True,
        verbose_name=_("Обкладинка книги"),
    )

    class Meta:
        verbose_name = _("Книга")
        verbose_name_plural = _("Книги")

    def __str__(self):
        return f"{self.title} — {self.author}"
