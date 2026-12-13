from data_structure.LRU_manual import LRUCache


def test_lru():
    c = LRUCache(2)
    c.put(1, 1)
    c.put(2, 2)
    assert c.get(1) == 1
    c.put(3, 3)
    assert c.get(2) is None
    assert c.get(3) == 3


def test_get_update():
    c = LRUCache(1)
    c.put(1, 1)
    c.put(1, 2)
    assert c.get(1) == 2 and len(c.map) == 1


def test_invariants():
    c = LRUCache(3)
    for i in range(10):
        c.put(i, i)
        keys, node = [], c.head.next
        while node is not c.tail and len(keys) < 10:
            keys.append(node.key)
            node = node.next
        assert len(keys) == len(c.map) <= 3


def test_capacity_zero():
    try:
        LRUCache(0)
    except ValueError as e:
        assert str(e) == "Capacity must be greater than 0"
    else:
        assert False, "Expected ValueError for capacity 0"
