from decimal import Decimal

from books.models import Book


class Cart:
    """Кошик покупця на основі Django sessions."""

    def __init__(self, request):
        self.session = request.session
        self.cart = self.session.get("cart", {})

    def save(self):
        """Збереження кошика в сесії."""
        self.session["cart"] = self.cart
        self.session.modified = True

    def add(self, book, quantity=1):
        """Додавання книги до кошика."""
        book_id = str(book.pk)

        if quantity < 1:
            raise ValueError("Кількість має бути більшою за нуль.")

        current_quantity = self.cart.get(book_id, 0)
        new_quantity = current_quantity + quantity

        if new_quantity > book.stock:
            raise ValueError("Недостатньо книг у наявності.")

        self.cart[book_id] = new_quantity
        self.save()

    def update(self, book, quantity):
        """Зміна кількості книг у кошику."""
        book_id = str(book.pk)

        if quantity <= 0:
            self.remove(book_id)
            return

        if quantity > book.stock:
            raise ValueError("Недостатньо книг у наявності.")

        self.cart[book_id] = quantity
        self.save()

    def remove(self, book_id):
        """Видалення книги з кошика."""
        book_id = str(book_id)

        if book_id in self.cart:
            del self.cart[book_id]
            self.save()

    def get_items(self):
        """Отримання книг і розрахунок вартості."""
        books = Book.objects.filter(
            id__in=self.cart.keys()
        ).select_related("category")

        items = []

        for book in books:
            quantity = self.cart[str(book.pk)]

            items.append({
                "book": book,
                "quantity": quantity,
                "price": book.price,
                "total_price": book.price * quantity,
            })

        return items

    def get_total_quantity(self):
        """Загальна кількість книг."""
        return sum(self.cart.values())

    def get_total_price(self):
        """Загальна вартість кошика."""
        return sum(
            (
                item["total_price"]
                for item in self.get_items()
            ),
            Decimal("0.00"),
        )

    def clear(self):
        """Очищення кошика."""
        self.cart = {}
        self.save()