"""unittest for min_heap"""

from data_structure.MIN_HEAP_manual import MinHeap

import heapq
import random


def test_order():
    h = MinHeap()
    for x in [5, 3, 8, 1, 4]:
        h.push(x)
    print(h.data)
    assert [h.pop() for _ in range(5)] == [1, 3, 4, 5, 8]


def test_random_vs_heapq():
    h, ref = MinHeap(), []
    for _ in range(5000):
        x = random.randint(0, 10000)
        h.push(x)
        heapq.heappush(ref, x)
    assert [h.pop() for _ in range(len(ref))] == [
        heapq.heappop(ref) for _ in range(len(ref))
    ]


def test_empty():
    h = MinHeap()
    try:
        h.pop()
    except IndexError:
        pass
    else:
        assert False, "expected IndexError"


def test_scheduler():
    h = MinHeap()
    h.push((3, "低优先级任务"))
    h.push((1, "高优先级任务"))
    h.push((2, "中优先级任务"))
    assert [h.pop()[1] for _ in range(3)] == [
        "高优先级任务",
        "中优先级任务",
        "低优先级任务",
    ]
