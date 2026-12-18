from django.db import transaction
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

from books.models import Book, Category
from books.cache_services import clear_books_cache


@receiver(post_save, sender=Book)
@receiver(post_delete, sender=Book)
@receiver(post_save, sender=Category)
@receiver(post_delete, sender=Category)
def invalidate_books_cache(sender, **kwargs):
    """Очищення кешу після зміни книг або категорій."""

    transaction.on_commit(clear_books_cache)
