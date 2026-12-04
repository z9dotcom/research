"""Visible smoke tests: one per module. The hidden tests are more thorough."""

import unittest
from datetime import datetime

from toolkit import roman, intervals, lru, slug, money, cron


class TestVisible(unittest.TestCase):
    def test_roman(self):
        self.assertEqual(roman.to_roman(4), "IV")

    def test_intervals(self):
        self.assertEqual(intervals.merge([(1, 3), (3, 5)]), [(1, 5)])

    def test_lru(self):
        cache = lru.LRUCache(1)
        cache.put("a", 1)
        self.assertEqual(cache.get("a"), 1)

    def test_slug(self):
        self.assertEqual(slug.slugify("Hello, World!"), "hello-world")

    def test_money(self):
        self.assertEqual(money.format_money(123456), "$1,234.56")

    def test_cron(self):
        self.assertEqual(
            cron.next_run("0 * * * *", datetime(2026, 3, 10, 14, 30)),
            datetime(2026, 3, 10, 15, 0),
        )


if __name__ == "__main__":
    unittest.main()
