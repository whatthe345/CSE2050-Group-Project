import unittest

from bst import BSTNode
from priority_queue import HeapPriorityQueue
from product import Product
from customer import Customer
from store import Store


def build_tree(keys):
    """Builds a tree from a list of prices, returning the root (put may change it)."""
    root = BSTNode(keys[0], [Product(keys[0], f"item{keys[0]}", keys[0])])
    for k in keys[1:]:
        root = root.put(k, [Product(k, f"item{k}", k)])
    return root


def in_order_keys(node):
    if node is None:
        return []
    return in_order_keys(node.left_child) + [node.key] + in_order_keys(node.right_child)


class TestBST(unittest.TestCase):
    def test_get_existing_key(self):
        root = build_tree([50, 30, 70, 20, 40])
        self.assertEqual(root.get(40).key, 40)
        self.assertEqual(root.get(50).key, 50)

    def test_get_missing_key_raises_key_error(self):
        root = build_tree([50, 30, 70])
        with self.assertRaises(KeyError):
            root.get(60)

    def test_single_node_tree(self):
        root = BSTNode(10, [Product(1, "pen", 10)])
        self.assertEqual(root.get(10), root)
        self.assertEqual(root.floor(10), root)
        self.assertEqual(root.ceil(10), root)
        self.assertIsNone(root.floor(5))
        self.assertIsNone(root.ceil(15))
        self.assertIsNone(root.remove(10))

    def test_duplicate_price_adds_to_product_list(self):
        root = build_tree([50, 30, 70])
        root = root.put(30, [Product(99, "duplicate", 30)])
        names = [p.get_name() for p in root.get(30).value]
        self.assertEqual(names, ["item30", "duplicate"])
        self.assertEqual(in_order_keys(root), [30, 50, 70])

    def test_floor_and_ceil_inside_range(self):
        root = build_tree([10, 20, 30, 40, 50])
        self.assertEqual(root.floor(35).key, 30)
        self.assertEqual(root.ceil(35).key, 40)
        self.assertEqual(root.floor(30).key, 30)
        self.assertEqual(root.ceil(30).key, 30)

    def test_floor_and_ceil_boundaries(self):
        root = build_tree([10, 20, 30, 40, 50])
        self.assertIsNone(root.floor(9))        # below stored range
        self.assertEqual(root.ceil(9).key, 10)
        self.assertEqual(root.floor(51).key, 50)  # above stored range
        self.assertIsNone(root.ceil(51))
        self.assertEqual(root.floor(10).key, 10)  # equal to min
        self.assertEqual(root.ceil(50).key, 50)   # equal to max

    def test_remove_leaf(self):
        root = build_tree([50, 30, 70])
        root = root.remove(30)
        self.assertEqual(in_order_keys(root), [50, 70])
        with self.assertRaises(KeyError):
            root.get(30)

    def test_remove_node_with_one_child(self):
        root = build_tree([50, 30, 70, 20])
        root = root.remove(30)
        self.assertEqual(in_order_keys(root), [20, 50, 70])
        self.assertEqual(root.get(20).key, 20)

    def test_remove_node_with_two_children(self):
        root = build_tree([50, 30, 70, 20, 40, 60, 80])
        root = root.remove(50)
        self.assertEqual(in_order_keys(root), [20, 30, 40, 60, 70, 80])
        with self.assertRaises(KeyError):
            root.get(50)

    def test_remove_sequence_preserves_keys_and_weights(self):
        def verify(node):
            if node is None:
                return 0
            size = 1 + verify(node.left_child) + verify(node.right_child)
            self.assertEqual(node.weight, size)
            return size

        root = build_tree([50, 30, 70, 20, 40, 60, 80])
        remaining = {20, 30, 40, 50, 60, 70, 80}
        for key in (20, 30, 50, 60, 70, 80, 40):
            root = root.remove(key)
            remaining.remove(key)
            self.assertEqual(in_order_keys(root), sorted(remaining))
            self.assertEqual(verify(root), len(remaining))
        self.assertIsNone(root)

    def test_remove_two_children_preserves_expected_links(self):
        root = build_tree([50, 30, 70, 20, 40])
        root = root.remove(20)
        root = root.remove(30)
        self.assertEqual(root.left.key, 40)
        root = root.remove(50)
        self.assertEqual(root.key, 40)
        self.assertEqual(root.right.key, 70)
        self.assertIsNone(root.left)
        self.assertEqual(root.weight, 2)

    def test_remove_missing_key_raises_key_error(self):
        root = build_tree([50, 30, 70])
        with self.assertRaises(KeyError):
            root.remove(99)

    def test_remove_only_node_returns_none(self):
        root = BSTNode(5, [Product(1, "a", 5)])
        self.assertIsNone(root.remove(5))


class TestRotations(unittest.TestCase):
    def test_rotate_left(self):
        # 10 -> right 20 -> right 30
        root = BSTNode(10, [])
        root.right_child = BSTNode(20, [])
        root.right_child.right_child = BSTNode(30, [])
        new_root = root.rotate_left(None)
        self.assertEqual(new_root.key, 20)
        self.assertEqual(new_root.left_child.key, 10)
        self.assertEqual(new_root.right_child.key, 30)
        self.assertEqual(in_order_keys(new_root), [10, 20, 30])

    def test_rotate_right(self):
        # 30 -> left 20 -> left 10
        root = BSTNode(30, [])
        root.left_child = BSTNode(20, [])
        root.left_child.left_child = BSTNode(10, [])
        new_root = root.rotate_right(None)
        self.assertEqual(new_root.key, 20)
        self.assertEqual(new_root.left_child.key, 10)
        self.assertEqual(new_root.right_child.key, 30)
        self.assertEqual(in_order_keys(new_root), [10, 20, 30])

    def test_rotation_reconnects_to_parent(self):
        parent = BSTNode(5, [])
        child = BSTNode(10, [])
        parent.right_child = child
        child.right_child = BSTNode(20, [])
        child.right_child.right_child = BSTNode(30, [])
        new_sub_root = child.rotate_left(parent)
        self.assertEqual(new_sub_root.key, 20)
        self.assertIs(parent.right_child, new_sub_root)
        self.assertEqual(in_order_keys(parent), [5, 10, 20, 30])

    def test_empty_side_triggers_rotation(self):
        root = build_tree([10, 20, 30])
        self.assertEqual(root.key, 10)
        root = root.put(40, [])
        self.assertEqual(root.key, 20)
        self.assertEqual(root.left.key, 10)
        self.assertEqual(root.right.key, 30)
        self.assertEqual(root.right.right.key, 40)
        self.assertEqual(root.weight, 4)
        root = build_tree([40, 30, 20])
        self.assertEqual(root.key, 40)
        root = root.put(10, [])
        self.assertEqual(root.key, 30)
        self.assertEqual(root.left.key, 20)
        self.assertEqual(root.right.key, 40)
        self.assertEqual(root.left.left.key, 10)
        self.assertEqual(root.weight, 4)

    def test_insertion_triggers_left_rotation(self):
        # Ascending inserts make the right side too heavy, so put() rotates left.
        root = build_tree([1, 2, 3, 4, 5])
        self.assertNotEqual(root.key, 1)
        self.assertEqual(in_order_keys(root), [1, 2, 3, 4, 5])

    def test_insertion_triggers_right_rotation(self):
        # Descending inserts make the left side too heavy, so put() rotates right.
        root = build_tree([5, 4, 3, 2, 1])
        self.assertNotEqual(root.key, 5)
        self.assertEqual(in_order_keys(root), [1, 2, 3, 4, 5])


class TestHeapPriorityQueue(unittest.TestCase):
    def test_new_queue_is_empty(self):
        q = HeapPriorityQueue()
        self.assertTrue(q.is_empty())
        self.assertEqual(len(q), 0)

    def test_empty_queue_find_and_remove_return_none(self):
        q = HeapPriorityQueue()
        self.assertIsNone(q.find_min())
        self.assertIsNone(q.remove_min())
        self.assertTrue(q.is_empty())

    def test_insert_find_min_remove_min(self):
        q = HeapPriorityQueue()
        q.insert("standard", 3)
        q.insert("overnight", 1)
        q.insert("expedited", 2)
        self.assertEqual(len(q), 3)
        self.assertFalse(q.is_empty())
        self.assertEqual(q.find_min(), "overnight")
        self.assertEqual(len(q), 3)  # find_min does not remove
        self.assertEqual(q.remove_min(), "overnight")
        self.assertEqual(q.remove_min(), "expedited")
        self.assertEqual(q.remove_min(), "standard")
        self.assertTrue(q.is_empty())

    def test_duplicate_priorities_keep_insertion_order(self):
        q = HeapPriorityQueue()
        for name in ["a", "b", "c", "d", "e"]:
            q.insert(name, 2)
        self.assertEqual(q.find_min(), "a")
        self.assertEqual([q.remove_min() for _ in range(5)], ["a", "b", "c", "d", "e"])

    def test_multiple_and_duplicate_priorities_mixed(self):
        q = HeapPriorityQueue()
        order = [("s1", 3), ("o1", 1), ("e1", 2), ("s2", 3), ("o2", 1), ("e2", 2)]
        for item, pr in order:
            q.insert(item, pr)
        result = [q.remove_min() for _ in range(len(order))]
        self.assertEqual(result, ["o1", "o2", "e1", "e2", "s1", "s2"])

    def test_heap_behavior_with_many_entries(self):
        q = HeapPriorityQueue()
        priorities = [3, 2, 1] * 10
        for i, pr in enumerate(priorities):
            q.insert((pr, i), pr)
        out = [q.remove_min() for _ in range(len(priorities))]
        self.assertEqual([p for p, _ in out], sorted(priorities))
        # within each priority, insertion order is preserved
        for pr in (1, 2, 3):
            idx = [i for p, i in out if p == pr]
            self.assertEqual(idx, sorted(idx))

    def test_invalid_priority_raises(self):
        q = HeapPriorityQueue()
        for bad in (0, 4, -1):
            with self.assertRaises(ValueError):
                q.insert("x", bad)
        self.assertTrue(q.is_empty())

    def test_interleaved_insert_and_remove(self):
        q = HeapPriorityQueue()
        q.insert("std", 3)
        q.insert("exp", 2)
        self.assertEqual(q.remove_min(), "exp")
        q.insert("over", 1)
        self.assertEqual(q.remove_min(), "over")
        self.assertEqual(q.remove_min(), "std")


class TestStoreMilestone5(unittest.TestCase):
    """Test price queries and rush-order processing through the Store API."""

    def setUp(self):
        self.store = Store()
        self.mouse = Product("P200", "Mouse", 25)
        self.keyboard = Product("P100", "Keyboard", 50)
        self.headphones = Product("P300", "Headphones", 80)

    def add_products(self):
        """Populate the catalog with three different prices."""
        for product in (self.keyboard, self.mouse, self.headphones):
            self.assertTrue(self.store.add_product(product))

    def checkout_order(self, customer_id):
        """Create a waiting order through checkout."""
        customer = Customer(customer_id, customer_id)
        self.assertTrue(self.store.add_customer(customer))
        customer.get_cart().add_product(self.mouse)
        return self.store.checkout(customer_id)

    def test_empty_price_tree(self):
        self.assertIsNone(self.store.find_product_at_or_below_price(50))
        self.assertIsNone(self.store.find_product_at_or_above_price(50))

    def test_price_queries_and_boundaries(self):
        self.add_products()
        self.assertIs(self.store.find_product_at_or_below_price(60), self.keyboard)
        self.assertIs(self.store.find_product_at_or_above_price(60), self.headphones)
        self.assertIs(self.store.find_product_at_or_below_price(50), self.keyboard)
        self.assertIs(self.store.find_product_at_or_above_price(50), self.keyboard)
        self.assertIsNone(self.store.find_product_at_or_below_price(10))
        self.assertIs(self.store.find_product_at_or_above_price(10), self.mouse)
        self.assertIs(self.store.find_product_at_or_below_price(100), self.headphones)
        self.assertIsNone(self.store.find_product_at_or_above_price(100))

    def test_duplicate_prices_and_m4_lookup(self):
        self.add_products()
        second = Product("P400", "Second keyboard", 50)
        self.assertTrue(self.store.add_product(second))
        self.assertFalse(self.store.add_product(Product("P100", "Duplicate ID", 1)))
        self.store.merge_sort_products()
        self.assertIs(self.store.find_product("P400"), second)
        self.assertIs(self.store.find_product_at_or_below_price(50), self.keyboard)
        self.assertIs(self.store.find_product_at_or_above_price(50), self.keyboard)
        self.assertIsNone(self.store.find_product_at_or_below_price(1))

    def test_priority_processing_and_insertion_order(self):
        self.add_products()
        a, b, c, d = [self.checkout_order(f"C{i}") for i in range(4)]
        for order, priority in ((a, 3), (d, 1), (c, 2), (b, 1)):
            self.assertTrue(self.store.add_priority_order(order.get_id(), priority))
        self.assertIsNone(self.store.process_next_order())
        for order in (d, b, c, a):
            self.assertIs(self.store.process_priority_order(), order)
            self.assertEqual(order.get_status(), "PROCESSING")
        self.assertIsNone(self.store.process_priority_order())
        self.assertIsNone(self.store.process_next_order())
        self.assertEqual(self.store.get_order_history(), [a, c, b, d])

    def test_normal_orders_keep_fifo_and_rush_is_not_repeated(self):
        self.add_products()
        a, b, c, d = [self.checkout_order(f"C{i}") for i in range(4)]
        self.assertTrue(self.store.add_priority_order(b.get_id(), 2))
        self.assertTrue(self.store.add_priority_order(d.get_id(), 1))
        self.assertIs(self.store.process_next_order(), a)
        self.assertIs(self.store.process_priority_order(), d)
        self.assertIs(self.store.process_next_order(), c)
        self.assertIsNone(self.store.process_next_order())
        self.assertIs(self.store.process_priority_order(), b)
        self.assertIsNone(self.store.process_next_order())
        self.assertIsNone(self.store.process_priority_order())

    def test_invalid_and_duplicate_priority_requests(self):
        self.add_products()
        order = self.checkout_order("C1")
        self.assertFalse(self.store.add_priority_order("missing", 1))
        for priority in (0, 4, -1, "1", 1.5, True):
            self.assertFalse(self.store.add_priority_order(order.get_id(), priority))
        self.assertTrue(self.store.add_priority_order(order.get_id(), 2))
        self.assertFalse(self.store.add_priority_order(order.get_id(), 1))
        self.assertIs(self.store.process_priority_order(), order)
        self.assertFalse(self.store.add_priority_order(order.get_id(), 1))
        self.assertIsNone(self.store.process_priority_order())
        normal = self.checkout_order("C2")
        self.assertIs(self.store.process_next_order(), normal)
        self.assertFalse(self.store.add_priority_order(normal.get_id(), 1))


if __name__ == "__main__":
    unittest.main()
