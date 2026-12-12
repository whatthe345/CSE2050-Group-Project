from customer import Customer
from product import Product
from linked_list import LinkedList
def make_list(n):
    """Wrap a non-iterable value in a list."""
    if hasattr(n, '__iter__'):
        return n
    else:
        return [n]
class Order:
    """Stores a snapshot of the customer’s purchased products."""

    def __init__(self, order_id: str, customer: Customer, items: list[Product]):
        """Create an order."""
        status = "PENDING"
        self.stat= status
        self.order_id = order_id
        self.customer = customer
        self.items = LinkedList()
        for item in items:
            self.items.add_last(item)
    def get_id(self):
        """Return the order ID."""
        return self.order_id
    def get_customer(self):
        """Return the customer who placed the order."""
        return self.customer
    def get_items(self):
        """Return the products in the order."""
        return self.items
    def get_status(self):
        """Return the current order status."""
        return self.stat
    def set_status(self,status: str) :
        """Set the status to one of the supported order statuses."""
        if status == "PENDING" or status == "PROCESSING" or status == "COMPLETED":
            self.stat = status
            print("Status Set")
        else:
            print("Invalid Status")
    def calculate_total(self):
        """Return the total price of all order items."""
        total = 0
        for item in self.items:
            total += item.get_price()
        return total