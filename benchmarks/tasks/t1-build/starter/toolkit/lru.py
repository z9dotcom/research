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
        raise NotImplementedError

    def get(self, key, default=None):
        raise NotImplementedError

    def put(self, key, value):
        raise NotImplementedError

    def __len__(self):
        raise NotImplementedError

    def __contains__(self, key):
        raise NotImplementedError

    def keys(self):
        raise NotImplementedError
