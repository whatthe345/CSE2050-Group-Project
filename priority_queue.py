class PriorityEntry:
    """An item with a priority and insertion sequence for stable ordering."""
    def __init__(self, item, priority):
        """Stores an item and its priority. The queue sets .sequence so that
        equal-priority entries are ordered by insertion."""
        self.item = item
        self.priority = priority
        self.sequence = 0

    def __lt__(self, other):
        return (self.priority, self.sequence) < (other.priority, other.sequence)


class HeapPriorityQueue:
    """A list-backed min-heap with FIFO tie breaking."""
    VALID_PRIORITIES = (1, 2, 3)  # 1 = Overnight, 2 = Expedited, 3 = Standard

    def __init__(self):
        """Creates an empty min-heap priority queue."""
        self._heap = []
        self._counter = 0

    def insert(self, item, priority):
        """Adds item with priority 1, 2, or 3 and restores heap order (upheap)."""
        if type(priority) is not int or priority not in self.VALID_PRIORITIES:
            raise ValueError("Priority must be 1, 2, or 3")
        entry = PriorityEntry(item, priority)
        entry.sequence = self._counter
        self._counter += 1
        self._heap.append(entry)
        self._upheap(len(self._heap) - 1)

    def find_min(self):
        """Returns the highest-priority item without removing it."""
        if not self._heap:
            raise IndexError("find_min from an empty priority queue")
        return self._heap[0].item

    def remove_min(self):
        """Removes and returns the highest-priority (earliest on ties) item."""
        if not self._heap:
            raise IndexError("remove_min from an empty priority queue")
        self._swap(0, len(self._heap) - 1)
        entry = self._heap.pop()
        if self._heap:
            self._downheap(0)
        return entry.item

    def __len__(self):
        """Return the number of entries in the queue."""
        return len(self._heap)

    def is_empty(self):
        """Return whether the queue has no entries."""
        return len(self._heap) == 0

    # ---------- heap helpers ----------
    def _swap(self, i, j):
        self._heap[i], self._heap[j] = self._heap[j], self._heap[i]

    def _upheap(self, i):
        while i > 0:
            parent = (i - 1) // 2
            if self._heap[i] < self._heap[parent]:
                self._swap(i, parent)
                i = parent
            else:
                break

    def _downheap(self, i):
        n = len(self._heap)
        while True:
            smallest = i
            left, right = 2 * i + 1, 2 * i + 2
            if left < n and self._heap[left] < self._heap[smallest]:
                smallest = left
            if right < n and self._heap[right] < self._heap[smallest]:
                smallest = right
            if smallest == i:
                break
            self._swap(i, smallest)
            i = smallest
