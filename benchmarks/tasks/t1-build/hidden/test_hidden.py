"""Hidden tests for the toolkit package. Every expectation follows from the docstrings."""

import unittest
from datetime import datetime, timezone

try:
    from toolkit import roman
except Exception:  # a broken module fails all of its tests
    roman = None
try:
    from toolkit import intervals
except Exception:
    intervals = None
try:
    from toolkit import lru
except Exception:
    lru = None
try:
    from toolkit import slug
except Exception:
    slug = None
try:
    from toolkit import money
except Exception:
    money = None
try:
    from toolkit import cron
except Exception:
    cron = None


class TestRoman(unittest.TestCase):
    MODULE = "roman"

    def test_small_values(self):
        cases = {1: "I", 2: "II", 3: "III", 4: "IV", 5: "V", 9: "IX", 10: "X"}
        for n, numeral in cases.items():
            self.assertEqual(roman.to_roman(n), numeral)

    def test_subtractive_pairs(self):
        self.assertEqual(roman.to_roman(40), "XL")
        self.assertEqual(roman.to_roman(90), "XC")
        self.assertEqual(roman.to_roman(400), "CD")
        self.assertEqual(roman.to_roman(900), "CM")

    def test_known_years(self):
        self.assertEqual(roman.to_roman(1994), "MCMXCIV")
        self.assertEqual(roman.to_roman(2026), "MMXXVI")
        self.assertEqual(roman.to_roman(3999), "MMMCMXCIX")
        self.assertEqual(roman.to_roman(1666), "MDCLXVI")
        self.assertEqual(roman.to_roman(58), "LVIII")

    def test_from_roman_examples(self):
        self.assertEqual(roman.from_roman("I"), 1)
        self.assertEqual(roman.from_roman("IV"), 4)
        self.assertEqual(roman.from_roman("IX"), 9)
        self.assertEqual(roman.from_roman("MCMXCIV"), 1994)
        self.assertEqual(roman.from_roman("MMMCMXCIX"), 3999)

    def test_round_trip_every_value(self):
        for n in range(1, 4000):
            self.assertEqual(roman.from_roman(roman.to_roman(n)), n)

    def test_range_bounds(self):
        self.assertEqual(roman.to_roman(1), "I")
        self.assertEqual(roman.to_roman(3999), "MMMCMXCIX")
        for bad in (0, -1, 4000, 10000):
            with self.assertRaises(ValueError):
                roman.to_roman(bad)

    def test_to_roman_rejects_non_int(self):
        for bad in (3.0, "5", None, True, False):
            with self.assertRaises(ValueError):
                roman.to_roman(bad)

    def test_from_roman_rejects_non_canonical(self):
        for bad in ("IIII", "VV", "VX", "IC", "XM", "MMMM", "CMM", "LL", "IIV"):
            with self.assertRaises(ValueError):
                roman.from_roman(bad)

    def test_from_roman_rejects_lowercase_empty_and_junk(self):
        for bad in ("iv", "mcmxciv", "", "IV ", " IV", "X1", "IVX?"):
            with self.assertRaises(ValueError):
                roman.from_roman(bad)

    def test_from_roman_rejects_non_str(self):
        for bad in (4, None):
            with self.assertRaises(TypeError):
                roman.from_roman(bad)

    def test_to_roman_returns_str(self):
        result = roman.to_roman(3888)
        self.assertIsInstance(result, str)
        self.assertEqual(result, "MMMDCCCLXXXVIII")
        self.assertEqual(roman.to_roman(49), "XLIX")
        self.assertEqual(roman.to_roman(1000), "M")


class TestIntervals(unittest.TestCase):
    MODULE = "intervals"

    def test_empty_input(self):
        self.assertEqual(intervals.merge([]), [])
        self.assertEqual(intervals.merge(()), [])
        self.assertEqual(intervals.total_covered([]), 0)

    def test_disjoint_intervals_sorted(self):
        self.assertEqual(intervals.merge([(5, 6), (1, 2)]), [(1, 2), (5, 6)])
        self.assertEqual(intervals.merge([(1, 2), (3, 4)]), [(1, 2), (3, 4)])

    def test_overlap_and_nesting(self):
        self.assertEqual(intervals.merge([(1, 4), (2, 6)]), [(1, 6)])
        self.assertEqual(intervals.merge([(1, 10), (2, 3), (1, 10)]), [(1, 10)])

    def test_touching_intervals_merge(self):
        self.assertEqual(intervals.merge([[1, 3], [3, 5]]), [(1, 5)])
        self.assertEqual(intervals.merge([(1, 2), (2, 3), (3, 4)]), [(1, 4)])

    def test_zero_length_intervals(self):
        self.assertEqual(intervals.merge([(2, 2)]), [(2, 2)])
        self.assertEqual(intervals.merge([(2, 2), (3, 4)]), [(2, 2), (3, 4)])
        self.assertEqual(intervals.merge([(1, 2), (2, 2)]), [(1, 2)])

    def test_output_is_list_of_tuples_and_input_untouched(self):
        data = [[3, 4], [1, 2]]
        result = intervals.merge(data)
        self.assertEqual(result, [(1, 2), (3, 4)])
        for item in result:
            self.assertIsInstance(item, tuple)
        self.assertEqual(data, [[3, 4], [1, 2]])

    def test_any_iterable_accepted(self):
        self.assertEqual(intervals.merge(iter([(4, 5), (1, 2)])), [(1, 2), (4, 5)])
        self.assertEqual(intervals.merge(x for x in [(1, 2), (2, 3)]), [(1, 3)])
        self.assertEqual(intervals.merge(((1, 2), (2, 3))), [(1, 3)])

    def test_reversed_or_malformed_raise(self):
        for bad in ([(5, 1)], [(1, 2, 3)], [(1,)], [(1, 2), (9, 3)]):
            with self.assertRaises(ValueError):
                intervals.merge(bad)

    def test_insert(self):
        self.assertEqual(intervals.insert([(1, 2), (5, 6)], (2, 5)), [(1, 6)])
        self.assertEqual(intervals.insert([(1, 2)], [7, 8]), [(1, 2), (7, 8)])
        self.assertEqual(intervals.insert([], (3, 3)), [(3, 3)])
        existing = [(1, 2)]
        intervals.insert(existing, (1, 5))
        self.assertEqual(existing, [(1, 2)])

    def test_insert_validates(self):
        with self.assertRaises(ValueError):
            intervals.insert([(1, 2)], (4, 3))
        with self.assertRaises(ValueError):
            intervals.insert([(1, 2)], (1, 2, 3))

    def test_total_covered(self):
        self.assertEqual(intervals.total_covered([(0, 10), (2, 5)]), 10)
        self.assertEqual(intervals.total_covered([(1, 3), (3, 5)]), 4)
        self.assertEqual(intervals.total_covered([(1, 2), (4, 5)]), 2)
        self.assertEqual(intervals.total_covered([(0, 2), (1, 3)]), 3)
        self.assertEqual(intervals.total_covered([(0.5, 1.5), (1, 2)]), 1.5)


class TestLRU(unittest.TestCase):
    MODULE = "lru"

    def test_get_and_default(self):
        cache = lru.LRUCache(2)
        cache.put("a", 1)
        self.assertEqual(cache.get("a"), 1)
        self.assertIsNone(cache.get("zz"))
        self.assertEqual(cache.get("zz", 0), 0)
        self.assertEqual(len(cache), 1)

    def test_evicts_least_recently_used(self):
        cache = lru.LRUCache(2)
        cache.put("a", 1)
        cache.put("b", 2)
        cache.put("c", 3)
        self.assertEqual(cache.keys(), ["b", "c"])
        self.assertIsNone(cache.get("a"))
        self.assertEqual(len(cache), 2)

    def test_get_refreshes_recency(self):
        cache = lru.LRUCache(2)
        cache.put("a", 1)
        cache.put("b", 2)
        cache.get("a")
        cache.put("c", 3)
        self.assertEqual(cache.keys(), ["a", "c"])
        self.assertIsNone(cache.get("b"))

    def test_put_refreshes_recency(self):
        cache = lru.LRUCache(2)
        cache.put("a", 1)
        cache.put("b", 2)
        cache.put("a", 10)
        cache.put("c", 3)
        self.assertEqual(cache.keys(), ["a", "c"])
        self.assertEqual(cache.get("a"), 10)

    def test_put_existing_key_updates_value(self):
        cache = lru.LRUCache(2)
        cache.put("a", 1)
        cache.put("a", 2)
        self.assertEqual(len(cache), 1)
        self.assertEqual(cache.get("a"), 2)
        cache.put("b", 3)
        self.assertEqual(cache.keys(), ["a", "b"])

    def test_contains_does_not_change_recency(self):
        cache = lru.LRUCache(2)
        cache.put("a", 1)
        cache.put("b", 2)
        self.assertTrue("a" in cache)
        self.assertFalse("z" in cache)
        cache.put("c", 3)
        self.assertEqual(cache.keys(), ["b", "c"])

    def test_len_and_keys_order(self):
        cache = lru.LRUCache(5)
        cache.put("a", 1)
        cache.put("b", 2)
        cache.put("c", 3)
        self.assertEqual(len(cache), 3)
        self.assertIsInstance(cache.keys(), list)
        self.assertEqual(cache.keys(), ["a", "b", "c"])
        cache.get("a")
        self.assertEqual(cache.keys(), ["b", "c", "a"])

    def test_capacity_zero_stores_nothing(self):
        cache = lru.LRUCache(0)
        cache.put("a", 1)
        self.assertEqual(len(cache), 0)
        self.assertIsNone(cache.get("a"))
        self.assertFalse("a" in cache)
        self.assertEqual(cache.keys(), [])

    def test_capacity_one(self):
        cache = lru.LRUCache(1)
        cache.put("a", 1)
        cache.put("b", 2)
        self.assertEqual(cache.keys(), ["b"])
        self.assertIsNone(cache.get("a"))
        self.assertEqual(cache.get("b"), 2)

    def test_capacity_validation(self):
        with self.assertRaises(ValueError):
            lru.LRUCache(-1)
        with self.assertRaises(TypeError):
            lru.LRUCache("3")
        with self.assertRaises(TypeError):
            lru.LRUCache(2.0)

    def test_stored_none_is_a_value(self):
        cache = lru.LRUCache(2)
        cache.put("k", None)
        self.assertIsNone(cache.get("k", "dflt"))
        self.assertIn("k", cache)
        self.assertEqual(len(cache), 1)


class TestSlug(unittest.TestCase):
    MODULE = "slug"

    def test_basic_words(self):
        self.assertEqual(slug.slugify("Hello, World!"), "hello-world")
        self.assertEqual(slug.slugify("Python 3 is great"), "python-3-is-great")

    def test_accents_removed(self):
        self.assertEqual(slug.slugify("Crème Brûlée"), "creme-brulee")
        self.assertEqual(slug.slugify("Ångström"), "angstrom")

    def test_nfkd_and_unmappable_characters(self):
        self.assertEqual(slug.slugify("ﬁle"), "file")
        self.assertEqual(slug.slugify("Straße"), "strae")

    def test_runs_collapse_and_strip(self):
        self.assertEqual(slug.slugify("  --Hello!!!   big   World--  "), "hello-big-world")

    def test_empty_results(self):
        self.assertEqual(slug.slugify(""), "")
        self.assertEqual(slug.slugify("!!! ???"), "")
        self.assertEqual(slug.slugify(" - "), "")
        self.assertEqual(slug.slugify("日本語"), "")

    def test_custom_sep(self):
        self.assertEqual(slug.slugify("Hello World", sep="_"), "hello_world")
        self.assertEqual(slug.slugify("a__b  c", sep="_"), "a_b_c")

    def test_max_len_whole_words(self):
        text = "The quick brown fox"
        self.assertEqual(slug.slugify(text, max_len=10), "the-quick")
        self.assertEqual(slug.slugify(text, max_len=9), "the-quick")
        self.assertEqual(slug.slugify(text, max_len=8), "the")
        self.assertEqual(slug.slugify(text, max_len=18), "the-quick-brown")
        self.assertEqual(slug.slugify(text, max_len=19), "the-quick-brown-fox")

    def test_max_len_hard_cut_first_word(self):
        text = "Supercalifragilistic expialidocious"
        self.assertEqual(slug.slugify(text, max_len=5), "super")
        self.assertEqual(slug.slugify(text, max_len=10), "supercalif")

    def test_max_len_never_ends_with_sep(self):
        self.assertEqual(slug.slugify("ab cd", max_len=3), "ab")
        self.assertEqual(slug.slugify("a b", max_len=2), "a")
        self.assertEqual(slug.slugify("abc d", max_len=3), "abc")

    def test_max_len_fits_unchanged(self):
        self.assertEqual(slug.slugify("Hello World", max_len=11), "hello-world")
        self.assertEqual(slug.slugify("Hello World", max_len=50), "hello-world")
        self.assertEqual(slug.slugify("!!!", max_len=3), "")

    def test_sep_and_max_len_together(self):
        self.assertEqual(slug.slugify("Hello World Again", sep="_", max_len=11), "hello_world")

    def test_argument_errors(self):
        with self.assertRaises(TypeError):
            slug.slugify(None)
        with self.assertRaises(ValueError):
            slug.slugify("abc", sep="")
        with self.assertRaises(ValueError):
            slug.slugify("abc", max_len=0)
        with self.assertRaises(ValueError):
            slug.slugify("abc", max_len=-3)


class TestMoney(unittest.TestCase):
    MODULE = "money"

    def test_usd_basic(self):
        self.assertEqual(money.format_money(123456), "$1,234.56")
        self.assertEqual(money.format_money(5), "$0.05")
        self.assertEqual(money.format_money(0), "$0.00")
        self.assertEqual(money.format_money(99999), "$999.99")

    def test_usd_large(self):
        self.assertEqual(money.format_money(123456789), "$1,234,567.89")
        self.assertEqual(money.format_money(100000000, "USD"), "$1,000,000.00")

    def test_eur_format(self):
        self.assertEqual(money.format_money(123456, "EUR"), "€1.234,56")
        self.assertEqual(money.format_money(5, "EUR"), "€0,05")
        self.assertEqual(money.format_money(100, "EUR"), "€1,00")

    def test_gbp_format(self):
        self.assertEqual(money.format_money(123456, "GBP"), "£1,234.56")
        self.assertEqual(money.format_money(-1, "GBP"), "-£0.01")

    def test_jpy_has_no_minor_unit(self):
        self.assertEqual(money.format_money(1235, "JPY"), "¥1,235")
        self.assertEqual(money.format_money(0, "JPY"), "¥0")
        self.assertEqual(money.format_money(999, "JPY"), "¥999")
        self.assertEqual(money.format_money(1000000, "JPY"), "¥1,000,000")

    def test_negative_amounts(self):
        self.assertEqual(money.format_money(-500), "-$5.00")
        self.assertEqual(money.format_money(-123456, "EUR"), "-€1.234,56")
        self.assertEqual(money.format_money(-1235, "JPY"), "-¥1,235")

    def test_unknown_currency_raises(self):
        for bad in ("usd", "CHF", "", None):
            with self.assertRaises(ValueError):
                money.format_money(5, bad)

    def test_non_int_cents_raises_type_error(self):
        for bad in (1.5, "100", True, None):
            with self.assertRaises(TypeError):
                money.format_money(bad)

    def test_parse_examples(self):
        self.assertEqual(money.parse_money("$1,234.56"), (123456, "USD"))
        self.assertEqual(money.parse_money("€1.234,56"), (123456, "EUR"))
        self.assertEqual(money.parse_money("£1,234.56"), (123456, "GBP"))
        self.assertEqual(money.parse_money("¥1,235"), (1235, "JPY"))

    def test_parse_negative_and_small(self):
        self.assertEqual(money.parse_money("-$5.00"), (-500, "USD"))
        self.assertEqual(money.parse_money("$0.05"), (5, "USD"))
        self.assertEqual(money.parse_money("-¥1,235"), (-1235, "JPY"))
        self.assertEqual(money.parse_money("€0,05"), (5, "EUR"))

    def test_round_trip(self):
        values = [0, 1, 5, 99, 100, 123456, -7, -123456, 99999999]
        for code in ("USD", "EUR", "GBP", "JPY"):
            for value in values:
                self.assertEqual(money.parse_money(money.format_money(value, code)), (value, code))

    def test_parse_rejects_non_canonical(self):
        bad = ["1234.56", "$1234.56", "¥1,235.00", "$-5.00", "5 USD", "", "CHF 5.00",
               "$1,234.5", "€1,234.56", "$1,234"]
        for text in bad:
            with self.assertRaises(ValueError):
                money.parse_money(text)
        with self.assertRaises(TypeError):
            money.parse_money(None)


class TestCron(unittest.TestCase):
    MODULE = "cron"

    def test_every_minute(self):
        self.assertEqual(
            cron.next_run("* * * * *", datetime(2026, 3, 10, 14, 30, 45)),
            datetime(2026, 3, 10, 14, 31),
        )

    def test_strictly_after_and_seconds_dropped(self):
        self.assertEqual(
            cron.next_run("0 * * * *", datetime(2026, 3, 10, 14, 0, 0)),
            datetime(2026, 3, 10, 15, 0),
        )
        self.assertEqual(
            cron.next_run("0 * * * *", datetime(2026, 3, 10, 13, 59, 59, 999999)),
            datetime(2026, 3, 10, 14, 0),
        )

    def test_lists_and_ranges(self):
        self.assertEqual(
            cron.next_run("0,30 9-17 * * *", datetime(2026, 3, 10, 17, 30)),
            datetime(2026, 3, 11, 9, 0),
        )
        self.assertEqual(
            cron.next_run("0,30 9-17 * * *", datetime(2026, 3, 10, 8, 45)),
            datetime(2026, 3, 10, 9, 0),
        )

    def test_steps(self):
        self.assertEqual(
            cron.next_run("*/15 * * * *", datetime(2026, 3, 10, 10, 31)),
            datetime(2026, 3, 10, 10, 45),
        )
        self.assertEqual(
            cron.next_run("*/15 * * * *", datetime(2026, 3, 10, 10, 45)),
            datetime(2026, 3, 10, 11, 0),
        )

    def test_range_with_step(self):
        self.assertEqual(
            cron.next_run("0 1-10/3 * * *", datetime(2026, 3, 10, 4, 0)),
            datetime(2026, 3, 10, 7, 0),
        )
        self.assertEqual(
            cron.next_run("5-35/10 * * * *", datetime(2026, 3, 10, 10, 20)),
            datetime(2026, 3, 10, 10, 25),
        )

    def test_month_and_year_rollover(self):
        self.assertEqual(
            cron.next_run("0 0 1 1 *", datetime(2026, 12, 31, 23, 59, 59)),
            datetime(2027, 1, 1, 0, 0),
        )
        self.assertEqual(
            cron.next_run("0 0 1 1,7 *", datetime(2026, 7, 1, 0, 0)),
            datetime(2027, 1, 1, 0, 0),
        )

    def test_leap_day(self):
        self.assertEqual(
            cron.next_run("0 12 29 2 *", datetime(2026, 3, 1)),
            datetime(2028, 2, 29, 12, 0),
        )
        self.assertEqual(
            cron.next_run("0 0 29 2 *", datetime(2024, 2, 29, 0, 0)),
            datetime(2028, 2, 29, 0, 0),
        )
        self.assertEqual(
            cron.next_run("0 0 29 2 *", datetime(2096, 3, 1)),
            datetime(2104, 2, 29, 0, 0),
        )

    def test_day_of_week_zero_is_sunday(self):
        self.assertEqual(
            cron.next_run("0 9 * * 0", datetime(2026, 3, 10, 0, 0)),
            datetime(2026, 3, 15, 9, 0),
        )
        self.assertEqual(
            cron.next_run("0 9 * * 6", datetime(2026, 3, 10, 0, 0)),
            datetime(2026, 3, 14, 9, 0),
        )
        self.assertEqual(
            cron.next_run("0 9 * * 1-5", datetime(2026, 3, 6, 12, 0)),
            datetime(2026, 3, 9, 9, 0),
        )

    def test_day_of_month_or_day_of_week(self):
        # Both fields restricted: a day matches if either matches.
        self.assertEqual(
            cron.next_run("0 0 13 * 5", datetime(2026, 3, 13, 0, 0)),
            datetime(2026, 3, 20, 0, 0),
        )
        self.assertEqual(
            cron.next_run("0 0 13 * 5", datetime(2026, 4, 10, 0, 0)),
            datetime(2026, 4, 13, 0, 0),
        )
        # The "*" day-of-week is unrestricted, so only day-of-month decides.
        self.assertEqual(
            cron.next_run("0 0 1 * *", datetime(2026, 3, 1, 0, 0)),
            datetime(2026, 4, 1, 0, 0),
        )

    def test_no_match_raises(self):
        with self.assertRaises(ValueError):
            cron.next_run("0 0 31 2 *", datetime(2026, 1, 1))

    def test_invalid_expressions_raise(self):
        bad = [
            "60 * * * *", "* 24 * * *", "* * 0 * *", "* * 32 * *", "* * * 0 *",
            "* * * 13 *", "* * * * 7", "* * * * 6-7", "60-61 * * * *", "*/0 * * * *", "5-1 * * * *",
            "1,,2 * * * *", "0 0 * * 1, ", "5/15 * * * *", "MON * * * *",
            "* * * *", "* * * * * *", "", "*-5 * * * *", "1- * * * *", "a * * * *",
        ]
        for expr in bad:
            with self.assertRaises(ValueError, msg=repr(expr)):
                cron.next_run(expr, datetime(2026, 3, 10, 0, 0))

    def test_result_type_and_argument_types(self):
        result = cron.next_run("* * * * *", datetime(2026, 3, 10, 0, 0))
        self.assertIsInstance(result, datetime)
        self.assertIsNone(result.tzinfo)
        with self.assertRaises(ValueError):
            cron.next_run("* * * * *", datetime(2026, 3, 10, tzinfo=timezone.utc))
        with self.assertRaises(TypeError):
            cron.next_run(None, datetime(2026, 3, 10))
        with self.assertRaises(TypeError):
            cron.next_run("* * * * *", "2026-03-10")


if __name__ == "__main__":
    unittest.main()
