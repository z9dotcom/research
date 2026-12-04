"""A fixed-capacity least-recently-used cache."""

from collections import OrderedDict


class LRUCache:
    """A fixed-capacity cache that evicts the least recently used entry.

    LRUCache(capacity) takes an int capacity. A negative capacity raises
    ValueError and a non-int capacity raises TypeError. Capacity 0 is allowed
    and the cache then stores nothing.

    Recency: get and put make their key the most recently used entry.
    __contains__ does not change recency.

    get(key, default=None) returns the value stored under key, or default if
    key is not stored. A missing key does not raise and is not added.

    put(key, value) stores value under key. If key is already stored, its value
    is replaced and the number of entries does not grow. If key is new and the
    cache is full, the least recently used entry is removed first. With
    capacity 0, put does nothing.

    len(cache) is the number of stored entries.
    key in cache is True if key is stored, and does not change recency.
    keys() returns a list of the stored keys ordered from least recently used
    to most recently used.
    """

    def __init__(self, capacity: int):
        if not isinstance(capacity, int):
            raise TypeError("capacity must be an int")
        if capacity < 0:
            raise ValueError("capacity must not be negative")
        self._capacity = capacity
        self._data = OrderedDict()

    def get(self, key, default=None):
        if key not in self._data:
            return default
        self._data.move_to_end(key)
        return self._data[key]

    def put(self, key, value):
        if self._capacity == 0:
            return
        if key in self._data:
            self._data[key] = value
            self._data.move_to_end(key)
            return
        if len(self._data) >= self._capacity:
            self._data.popitem(last=False)
        self._data[key] = value

    def __len__(self):
        return len(self._data)

    def __contains__(self, key):
        return key in self._data

    def keys(self):
        return list(self._data.keys())
