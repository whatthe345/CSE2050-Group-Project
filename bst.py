class BSTNode:
    """A price-keyed binary search tree node with a cached subtree weight."""
    def __init__(self,key, value):
        """Creates a node in a tree"""
        self.key = key
        self.value = value if isinstance(value, list) else [value]
        self.left_child = None
        self.right_child = None
        self.weight = 1  

    @property
    def left(self):
        """Return the left child."""
        return self.left_child

    @left.setter
    def left(self, node):
        """Set the left child."""
        self.left_child = node

    @property
    def right(self):
        """Return the right child."""
        return self.right_child

    @right.setter
    def right(self, node):
        """Set the right child."""
        self.right_child = node

    def get(self,key):
        """Gets a node given a key"""
        node = self
        while node is not None:
            if key == node.key:
                return node
            node = node.left_child if key < node.key else node.right_child
        raise KeyError(key)
    def floor(self, key):
        """finds the node with the greatest key below the given one"""
        best = None
        node = self
        while node is not None:
            if node.key == key:
                return node
            if node.key < key:
                best = node
                node = node.right_child
            else:
                node = node.left_child
        return best
    
    def _weight(self, node):
        """turns the weight into a callable function"""
        return node.weight if node is not None else 0
    
    def _update_weight(self):
        """updates the weight"""
        self.weight = 1 + self._weight(self.left_child) + self._weight(self.right_child)
        
    def rotate_left(self, parent):
        """rotates a tree left givena root"""
        new_root = self.right_child
        self.right_child = new_root.left_child
        new_root.left_child = self

        self._update_weight()
        new_root._update_weight()

        if parent is not None:
            if parent.left_child is self:
                parent.left_child = new_root
            else:
                parent.right_child = new_root
            parent._update_weight()
        return new_root

    def rotate_right(self, parent):
        """rotates right when given a parent"""
        new_root = self.left_child
        self.left_child = new_root.right_child
        new_root.right_child = self
        self._update_weight()
        new_root._update_weight()
        if parent is not None:
            if parent.left_child is self:
                parent.left_child = new_root
            else:
                parent.right_child = new_root
            parent._update_weight()
        return new_root    
    
    def put(self, key, value):
        """puts a new entry into a tree and then reblanaces a tree if it is to weighted to one side"""
        if key == self.key:
            if isinstance(value, list):
                self.value.extend(value)
            else:
                self.value.append(value)
            return self
        old_weight = self.weight
        if key < self.key:
            if self.left_child is None:
                self.left_child = BSTNode(key, value)
            else:
                self.left_child = self.left_child.put(key, value)
        else:
            if self.right_child is None:
                self.right_child = BSTNode(key, value)
            else:
                self.right_child = self.right_child.put(key, value)
        self._update_weight()
        # Adding products to an existing price does not insert a new node.
        if self.weight == old_weight:
            return self
        left_w = self._weight(self.left_child)
        right_w = self._weight(self.right_child)
        # A minimum of four nodes prevents trivial two-node rotations.
        if self.weight >= 4 and left_w >= 4 * right_w:
            return self.rotate_right(None)
        if self.weight >= 4 and right_w >= 4 * left_w:
            return self.rotate_left(None)
        return self
    def ceil(self, key):
        """floor but up"""
        best = None
        node = self
        while node is not None:
            if node.key == key:
                return node
            if node.key > key:
                best = node
                node = node.left_child
            else:
                node = node.right_child
        return best

    def _max_node(self):
        """Return the rightmost node in this subtree."""
        node = self
        while node.right_child is not None:
            node = node.right_child
        return node

    def remove(self, key):
        """removes a value from a tree"""
        if key < self.key:
            if self.left_child is None:
                raise KeyError(key)
            self.left_child = self.left_child.remove(key)
        elif key > self.key:
            if self.right_child is None:
                raise KeyError(key)
            self.right_child = self.right_child.remove(key)
        else:
            if self.left_child is None:      # leaf or only right child
                return self.right_child
            if self.right_child is None:     # only left child
                return self.left_child
            # Two children: replace with the in-order predecessor.
            predecessor = self.left_child._max_node()
            self.key = predecessor.key
            self.value = predecessor.value
            self.left_child = self.left_child.remove(predecessor.key)

        self._update_weight()
        return self
