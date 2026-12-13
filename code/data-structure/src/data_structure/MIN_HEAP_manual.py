"""Manually implementing MIN_HEAP using list"""


class MinHeap:
    def __init__(self):
        self.data: list = []

    def __len__(self):
        return len(self.data)

    def peek(self):
        if len(self) == 0:
            raise IndexError("peek from empty heap")
        return self.data[0]

    def push(self, value):
        self.data.append(value)
        self._sift_up(len(self.data) - 1)

    def pop(self):
        if len(self) == 0:
            raise IndexError("pop from empty heap")
        min_value = self.data[0]
        last_value = self.data.pop()
        if len(self) > 0:
            self.data[0] = last_value
            self._sift_down(0)
        return min_value

    def _sift_up(self, i: int):
        while i > 0:
            parent = (i - 1) // 2
            if self.data[i] < self.data[parent]:
                self.data[i], self.data[parent] = self.data[parent], self.data[i]
                i = parent
            else:
                break

    def _sift_down(self, i: int):
        n = len(self.data)
        while True:
            left = 2 * i + 1
            right = 2 * i + 2
            smallest = i

            if left < n and self.data[left] < self.data[smallest]:
                smallest = left
            if right < n and self.data[right] < self.data[smallest]:
                smallest = right

            if smallest != i:
                self.data[i], self.data[smallest] = self.data[smallest], self.data[i]
                i = smallest
            else:
                break
