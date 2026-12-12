from product import Product
from customer import Customer 
from order import Order
from order_queue import OrderQueue
from stack import Stack
from algorithms import bubble_sort, selection_sort, binary_search,insertion_sort, recursive_total_price, fewest_coins, merge_sort, quick_sort, quick_select
from hash_mapping import HashMapping
from bst import BSTNode
from priority_queue import HeapPriorityQueue

class Store:
    """Manage the marketplace catalog, customers, and order processing."""
    
    def __init__(self):
        """Initializes a store with empty product and customer records and order logs"""
        self.products = []
        self.customers = []
        self.orders = []
        self.order_queue = OrderQueue()
        self.processed = Stack()
        self.order_counter = 0
        self.hashmapping = HashMapping()
        self.price_bst = None
        self.priority_queue = HeapPriorityQueue()
        self._priority_order_ids = set()

    def add_product(self, product: Product):
        """Adds a product to product inventroy if product id doesn't exist and adds it to the hash mapping"""

        for prod in self.products:
            if prod.get_id() == product.get_id():
                return False 

        self.products.append(product)
        self.hashmapping.put(product.get_id(),product)
        price = product.get_price()
        if self.price_bst is None:
            self.price_bst = BSTNode(price, [product])
        else:
            self.price_bst = self.price_bst.put(price, [product])
        return True

    def find_product_at_or_below_price(self, price):
        """Return the first product at the greatest stored price at or below price."""
        if self.price_bst is None:
            return None
        node = self.price_bst.floor(price)
        return node.value[0] if node is not None else None

    def find_product_at_or_above_price(self, price):
        """Return the first product at the smallest stored price at or above price."""
        if self.price_bst is None:
            return None
        node = self.price_bst.ceil(price)
        return node.value[0] if node is not None else None

    def find_product(self, product_id: str):
        """Returns the product with this ID using the hash mapping, or None if not found"""
        try:
            return self.hashmapping.get(product_id)
        except KeyError:
            return None


    def add_customer(self, customer:Customer):
        """Registers a customer if their customer ID is unique"""
        
        for cust in self.customers: 
            if cust.get_id() == customer.get_id():
                return False 

        self.customers.append(customer)
        return True

    def find_customer(self, customer_id: str):
        """Searches for and returns a customer by ID, or None if not found""" 

        for cust in self.customers: 
            if cust.get_id() == customer_id: 
                return cust

        return None
    def find_order(self, order_id: str):
        """Finds and returns an Order by ID, or None if not found"""
 
        for order in self.orders:
            if order.get_id() == order_id:
                return order
        return None
    def get_orders(self):
        """Return a copy of the list of orders."""
        return list(self.orders)
    def checkout(self, customer_id: str):
        """Creates an Order from the customer's cart, adds it to the
        store's orders, enqueues it, clears the cart, and returns it.
        Returns None for an unknown customer or empty cart."""
 
        customer = self.find_customer(customer_id)
        if customer is None:
            return None
 
        cart = customer.get_cart()
        if cart.is_empty():
            return None
 
        self.order_counter += 1
        order_id = f"O{self.order_counter}"
 
        # Copy the items so clearing the cart doesn't affect the order
        order = Order(order_id, customer, list(cart.get_items()))
 
        self.orders.append(order)
        self.order_queue.enqueue(order)
        cart.clear()
        return order
    def process_next_order(self):
        """Dequeues the oldest waiting order. Returns None if no order is waiting."""
 
        order = self.order_queue.dequeue()
        if order is None:
            return None
 
        order.set_status("PROCESSING")
        self.processed.push(order)
        return order
    def add_priority_order(self, order_id, priority):
        """Move a waiting order to the priority queue, preserving normal FIFO order."""
        if type(priority) is not int or priority not in (1, 2, 3):
            return False
        order = self.find_order(order_id)
        if order is None or order.get_status() != "PENDING" or order_id in self._priority_order_ids:
            return False

        # Cycle through the FIFO once, removing only the selected order.
        # All other orders are re-enqueued in their original order.
        found = False
        for _ in range(self.order_queue.size()):
            waiting = self.order_queue.dequeue()
            if waiting is order:
                found = True
            else:
                self.order_queue.enqueue(waiting)
        if not found:
            return False
        self.priority_queue.insert(order, priority)
        self._priority_order_ids.add(order_id)
        return True

    def process_priority_order(self):
        """Process the earliest waiting order with the highest priority."""
        if self.priority_queue.is_empty():
            return None
        order = self.priority_queue.remove_min()
        self._priority_order_ids.discard(order.get_id())
        order.set_status("PROCESSING")
        self.processed.push(order)
        return order

    def get_order_history(self):
        """Returns a list of all processed orders"""
 
        history = []
        while not self.processed.is_empty():
            history.append(self.processed.pop())
 
        # Push back oldest-first so the original stack order is restored
        for order in reversed(history):
            self.processed.push(order)
 
        return history

    def bubble_sort_products(self):
        """sort the store products by ID using bubble sort."""
        bubble_sort(self.products)

    def selection_sort_products(self):
        """sort the store's products by ID using selection sort."""
        selection_sort(self.products)
    def insertion_sort_products(self):
        """sort the store's products by ID using insertion sort."""
        insertion_sort(self.products)
    def recursive_catalog_total(self):
        """Calculate the cost of every product recurively"""
        return recursive_total_price(self.products)
    def binary_search_product(self, product_id: str):
        """return the matching product or none if not found."""
        index = binary_search(self.products, product_id)

        if index == -1:
            return None

        return self.products[index]
    def calculate_change (self,coins: list[int], amount: int):
        """Return the minimum number of coins needed for an amount."""
        return fewest_coins(coins,amount)

    def merge_sort_products(self):
        """Sort the store's products by ID using merge sort."""
        merge_sort(self.products)

    def quick_sort_products(self):
        """Sort the store's products by ID using quick sort."""
        quick_sort(self.products)

    def quick_select_product(self, k: int):
        """Return the kth smallest product by ID, or None for an invalid rank."""
        return quick_select(self.products, k)

