import csv
import io
import unittest
from datetime import date
from decimal import Decimal

from shop import pricing, report
from shop.inventory import Inventory
from shop.models import Product
from shop.orders import Order


def product(sku, price, name=None, category="tools"):
    return Product(sku, name or sku, category, Decimal(price))


class TestBug1(unittest.TestCase):
    """Bulk tier boundaries: 10 or more units get 10% off, 50 or more get 20% off."""

    def test_ten_units_get_ten_percent(self):
        self.assertEqual(pricing.line_total(product("A1", "10.00"), 10), Decimal("90.00"))

    def test_fifty_units_get_twenty_percent(self):
        self.assertEqual(pricing.line_total(product("A1", "1.00"), 50), Decimal("40.00"))


class TestBug2(unittest.TestCase):
    """Tax is computed in Decimal, never float, and rounded with ROUND_HALF_UP."""

    def test_tax_rounds_half_up_in_decimal(self):
        self.assertEqual(pricing.tax(Decimal("0.35"), Decimal("0.10")), Decimal("0.04"))

    def test_order_tax_and_total_use_decimal(self):
        inv = Inventory()
        inv.add_stock("A1", 5)
        order = Order("o1", inv)
        order.add_item(product("A1", "0.35"), 1)
        self.assertEqual(order.tax(), Decimal("0.04"))
        self.assertEqual(order.total(), Decimal("0.39"))


class TestBug3(unittest.TestCase):
    """Each order keeps its own event log; a new order starts with an empty log."""

    def test_new_order_starts_with_empty_log(self):
        inv = Inventory()
        inv.add_stock("A1", 5)
        first = Order("o1", inv)
        first.add_item(product("A1", "1.00"), 1)
        second = Order("o2", inv)
        self.assertEqual(second.events, [])

    def test_orders_have_distinct_event_logs(self):
        inv = Inventory()
        first = Order("o1", inv)
        second = Order("o2", inv)
        self.assertIsNot(first.events, second.events)


class TestBug4(unittest.TestCase):
    """A coupon is valid through its expiry date, inclusive."""

    def test_coupon_applies_on_its_expiry_date(self):
        inv = Inventory()
        inv.add_stock("A1", 5)
        order = Order("o1", inv)
        order.add_item(product("A1", "10.00"), 1)
        order.apply_coupon("SAVE10", date(2026, 12, 31))
        self.assertEqual(order.discount(), Decimal("1.00"))

    def test_coupon_rejected_the_day_after_expiry(self):
        inv = Inventory()
        inv.add_stock("A1", 5)
        order = Order("o1", inv)
        order.add_item(product("A1", "10.00"), 1)
        with self.assertRaises(ValueError):
            order.apply_coupon("SAVE10", date(2027, 1, 1))


class TestBug5(unittest.TestCase):
    """release() never takes more than is reserved."""

    def test_release_returns_only_the_reserved_count(self):
        inv = Inventory()
        inv.add_stock("A1", 5)
        inv.reserve("A1", 3)
        self.assertEqual(inv.release("A1", 5), 3)

    def test_release_over_reservation_leaves_nothing_reserved(self):
        inv = Inventory()
        inv.add_stock("A1", 5)
        inv.reserve("A1", 3)
        inv.release("A1", 5)
        self.assertEqual(inv.reserved("A1"), 0)
        self.assertEqual(inv.available("A1"), 5)


class TestBug6(unittest.TestCase):
    """cancel() releases the reserved stock for every line item."""

    def test_cancel_restores_every_line(self):
        inv = Inventory()
        inv.add_stock("A1", 10)
        inv.add_stock("B2", 10)
        order = Order("o1", inv)
        order.add_item(product("A1", "1.00"), 2)
        order.add_item(product("B2", "1.00"), 3)
        order.cancel()
        self.assertEqual(inv.available("A1"), 10)
        self.assertEqual(inv.available("B2"), 10)

    def test_cancel_restores_three_lines(self):
        inv = Inventory()
        for sku in ("A1", "B2", "C3"):
            inv.add_stock(sku, 4)
        order = Order("o1", inv)
        order.add_item(product("A1", "1.00"), 1)
        order.add_item(product("B2", "1.00"), 2)
        order.add_item(product("C3", "1.00"), 3)
        order.cancel()
        self.assertEqual([inv.reserved(sku) for sku in ("A1", "B2", "C3")], [0, 0, 0])


class TestBug7(unittest.TestCase):
    """Products with equal revenue are ordered by name, ascending."""

    def _orders(self):
        inv = Inventory()
        inv.add_stock("Z1", 5)
        inv.add_stock("A1", 5)
        zebra = Order("o1", inv)
        zebra.add_item(product("Z1", "5.00", name="Zebra"), 1)
        apple = Order("o2", inv)
        apple.add_item(product("A1", "5.00", name="Apple"), 1)
        return [zebra, apple]

    def test_equal_revenue_is_ordered_by_name(self):
        self.assertEqual(
            report.top_products(self._orders(), 2),
            [("Apple", Decimal("5.00")), ("Zebra", Decimal("5.00"))],
        )

    def test_revenue_still_ranks_before_name(self):
        inv = Inventory()
        for sku in ("Z1", "A1", "M1"):
            inv.add_stock(sku, 5)
        zebra = Order("o1", inv)
        zebra.add_item(product("Z1", "5.00", name="Zebra"), 1)
        apple = Order("o2", inv)
        apple.add_item(product("A1", "5.00", name="Apple"), 1)
        mango = Order("o3", inv)
        mango.add_item(product("M1", "9.00", name="Mango"), 1)
        self.assertEqual(
            report.top_products([zebra, apple, mango], 3),
            [("Mango", Decimal("9.00")), ("Apple", Decimal("5.00")), ("Zebra", Decimal("5.00"))],
        )


class TestBug8(unittest.TestCase):
    """to_csv() quotes fields exactly as the csv module does."""

    def _parse(self, text):
        return list(csv.reader(io.StringIO(text)))

    def test_comma_in_field_is_quoted(self):
        text = report.to_csv([["Smith, John", "3"]])
        self.assertEqual(self._parse(text), [["Smith, John", "3"]])

    def test_newline_in_field_is_quoted(self):
        text = report.to_csv([["line one\nline two", "1"]])
        self.assertEqual(self._parse(text), [["line one\nline two", "1"]])

    def test_leading_quote_is_escaped(self):
        text = report.to_csv([['"quoted"', "1"]])
        self.assertEqual(self._parse(text), [['"quoted"', "1"]])


if __name__ == "__main__":
    unittest.main()
