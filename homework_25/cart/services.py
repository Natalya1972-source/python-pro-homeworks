from decimal import Decimal

from books.models import Book


class Cart:
    """Кошик покупця на основі Django sessions."""

    def __init__(self, request):
        """Ініціалізує кошик та очищує некоректні дані сесії."""

        self.session = request.session
        raw_cart = self.session.get("cart", {})

        self.cart = {}

        if isinstance(raw_cart, dict):

            for book_id, quantity in raw_cart.items():

                # Перевіряємо ідентифікатор книги
                if (
                    not isinstance(book_id, str)
                    or not book_id.isascii()
                    or not book_id.isdigit()
                    or book_id.startswith("0")
                    or len(book_id) > 19
                    or int(book_id) > 2**63 - 1
                ):
                    continue

                # Перевіряємо кількість книг
                if (
                    type(quantity) is not int
                    or quantity <= 0
                    or quantity > 2**31 - 1
                ):
                    continue

                self.cart[book_id] = quantity

        # Зберігаємо виправлений стан сесії
        if self.cart != raw_cart:
            self.save()

    def save(self):
        """Зберігає поточний стан кошика в сесії."""

        self.session["cart"] = self.cart
        self.session.modified = True

    def add(self, book, quantity=1):
        """Додає книгу з перевіркою кількості та залишку."""

        book_id = str(book.pk)

        if type(quantity) is not int:
            raise ValueError(
                "Кількість має бути цілим числом."
            )

        if quantity < 1:
            raise ValueError(
                "Кількість має бути більшою за нуль."
            )

        current_quantity = self.cart.get(book_id, 0)
        new_quantity = current_quantity + quantity

        if new_quantity > book.stock:
            raise ValueError(
                "Недостатньо книг у наявності."
            )

        self.cart[book_id] = new_quantity
        self.save()

    def update(self, book, quantity):
        """Змінює кількість або видаляє книгу при нулі."""

        book_id = str(book.pk)

        if type(quantity) is not int:
            raise ValueError(
                "Кількість має бути цілим числом."
            )

        if quantity < 0:
            raise ValueError(
                "Кількість не може бути від'ємною."
            )

        if quantity == 0:
            self.remove(book_id)
            return

        if quantity > book.stock:
            raise ValueError(
                "Недостатньо книг у наявності."
            )

        self.cart[book_id] = quantity
        self.save()

    def remove(self, book_id):
        """Видаляє зазначену книгу з кошика."""

        book_id = str(book_id)

        if book_id in self.cart:
            del self.cart[book_id]
            self.save()

    def get_items(self):
        """Повертає актуальні позиції та очищує видалені книги."""

        books = Book.objects.filter(
            id__in=self.cart.keys()
        ).select_related("category")

        items = []
        existing_ids = set()

        for book in books:

            book_id = str(book.pk)
            existing_ids.add(book_id)

            quantity = self.cart[book_id]

            items.append({
                "book": book,
                "quantity": quantity,
                "price": book.price,
                "total_price": book.price * quantity,
            })

        # Видаляємо записи книг, яких більше немає в БД
        missing_ids = self.cart.keys() - existing_ids

        if missing_ids:

            for book_id in missing_ids:
                del self.cart[book_id]

            self.save()

        return items

    def get_total_quantity(self):
        """Обчислює кількість книг за актуальними позиціями."""

        return sum(
            item["quantity"]
            for item in self.get_items()
        )

    def get_total_price(self):
        """Обчислює загальну вартість актуальних позицій."""

        return sum(
            (
                item["total_price"]
                for item in self.get_items()
            ),
            Decimal("0.00"),
        )

    def clear(self):
        """Повністю очищує кошик покупця."""

        self.cart = {}
        self.save()
