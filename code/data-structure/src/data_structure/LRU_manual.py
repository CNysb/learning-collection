"""Manually implement LRU cache using dictionary and doubly linked list"""


class Node:
    def __init__(self, key=None, value=None):
        self.key = key
        self.value = value
        self.prev: Node | None = None
        self.next: Node | None = None


class LRUCache:
    def __init__(self, capacity: int):
        if capacity <= 0:
            raise ValueError("Capacity must be greater than 0")
        self.capacity = capacity
        self.map = {}
        self.head: Node = Node()
        self.tail: Node = Node()
        self.head.next = self.tail
        self.tail.prev = self.head

    def _remove(self, node: Node):
        node.prev.next = node.next
        node.next.prev = node.prev
        self.map.pop(node.key)

    def _add_front(self, node: Node):
        self.map[node.key] = node
        node.prev = self.head
        node.next = self.head.next
        self.head.next.prev = node
        self.head.next = node

    def get(self, key):
        if key in self.map:
            node = self.map[key]
            self._remove(node)
            self._add_front(node)
            return node.value
        else:
            return

    def put(self, key, value):
        if key in self.map:
            node = self.map[key]
            node.value = value
            self._remove(node)
            self._add_front(node)
        else:
            if len(self.map) >= self.capacity:
                self._remove(self.tail.prev)
            new_node = Node(key, value)
            self._add_front(new_node)
