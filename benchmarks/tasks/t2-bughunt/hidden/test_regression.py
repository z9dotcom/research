import unittest
from datetime import date
from decimal import Decimal

from shop import pricing, report
from shop.inventory import Inventory
from shop.models import LineItem, Product
from shop.orders import Order


def product(sku, price, name=None, category="tools"):
    return Product(sku, name or sku, category, Decimal(price))


class TestRegressionPricing(unittest.TestCase):
    def test_small_line_has_no_discount(self):
        self.assertEqual(pricing.line_total(product("A1", "2.50"), 9), Decimal("22.50"))

    def test_eleven_units_get_ten_percent(self):
        self.assertEqual(pricing.line_total(product("A1", "2.00"), 11), Decimal("19.80"))

    def test_sixty_units_get_twenty_percent(self):
        self.assertEqual(pricing.line_total(product("A1", "1.00"), 60), Decimal("48.00"))

    def test_line_total_rounds_half_up(self):
        self.assertEqual(pricing.line_total(product("A1", "0.015"), 1), Decimal("0.02"))

    def test_tax_rounds_normal_case(self):
        self.assertEqual(pricing.tax(Decimal("12.34"), Decimal("0.10")), Decimal("1.23"))


class TestRegressionModels(unittest.TestCase):
    def test_negative_price_is_rejected(self):
        with self.assertRaises(ValueError):
            product("A1", "-1.00")

    def test_zero_quantity_line_is_rejected(self):
        with self.assertRaises(ValueError):
            LineItem(product("A1", "1.00"), 0)


class TestRegressionInventory(unittest.TestCase):
    def test_remove_stock_cannot_take_reserved_units(self):
        inv = Inventory()
        inv.add_stock("A1", 5)
        inv.reserve("A1", 4)
        with self.assertRaises(ValueError):
            inv.remove_stock("A1", 2)

    def test_partial_release_keeps_the_rest_reserved(self):
        inv = Inventory()
        inv.add_stock("A1", 10)
        inv.reserve("A1", 6)
        self.assertEqual(inv.release("A1", 4), 4)
        self.assertEqual(inv.reserved("A1"), 2)
        self.assertEqual(inv.available("A1"), 8)

    def test_low_stock_is_sorted_by_sku(self):
        inv = Inventory()
        inv.add_stock("B", 2)
        inv.add_stock("A", 1)
        inv.add_stock("C", 9)
        self.assertEqual(inv.low_stock(2), ["A", "B"])


class TestRegressionOrders(unittest.TestCase):
    def test_same_product_merges_into_one_line(self):
        inv = Inventory()
        inv.add_stock("A1", 20)
        order = Order("o1", inv)
        order.add_item(product("A1", "1.00"), 5)
        order.add_item(product("A1", "1.00"), 6)
        self.assertEqual(len(order.lines), 1)
        self.assertEqual(order.lines[0].quantity, 11)

    def test_bulk_discount_uses_combined_quantity(self):
        inv = Inventory()
        inv.add_stock("A1", 20)
        order = Order("o1", inv)
        order.add_item(product("A1", "1.00"), 6)
        order.add_item(product("A1", "1.00"), 5)
        self.assertEqual(order.subtotal(), Decimal("9.90"))

    def test_coupon_discount_and_total(self):
        inv = Inventory()
        inv.add_stock("A1", 5)
        order = Order("o1", inv)
        order.add_item(product("A1", "10.00"), 1)
        order.apply_coupon("SAVE10", date(2026, 12, 1))
        self.assertEqual(order.discount(), Decimal("1.00"))
        self.assertEqual(order.tax(), Decimal("0.90"))
        self.assertEqual(order.total(), Decimal("9.90"))

    def test_unknown_coupon_is_rejected(self):
        inv = Inventory()
        inv.add_stock("A1", 5)
        order = Order("o1", inv)
        order.add_item(product("A1", "10.00"), 1)
        with self.assertRaises(ValueError):
            order.apply_coupon("NOPE", date(2026, 12, 1))

    def test_expired_coupon_is_rejected(self):
        inv = Inventory()
        inv.add_stock("A1", 5)
        order = Order("o1", inv)
        order.add_item(product("A1", "10.00"), 1)
        with self.assertRaises(ValueError):
            order.apply_coupon("SAVE10", date(2027, 1, 1))

    def test_cancel_twice_restores_stock_once(self):
        inv = Inventory()
        inv.add_stock("A1", 10)
        order = Order("o1", inv)
        order.add_item(product("A1", "1.00"), 2)
        order.cancel()
        order.cancel()
        self.assertEqual(inv.available("A1"), 10)


class TestRegressionReport(unittest.TestCase):
    def test_cancelled_orders_are_excluded(self):
        inv = Inventory()
        inv.add_stock("A1", 5)
        order = Order("o1", inv)
        order.add_item(product("A1", "3.00", category="tools"), 2)
        order.cancel()
        self.assertEqual(report.sales_by_category([order]), {})

    def test_top_products_returns_at_most_n_by_revenue(self):
        inv = Inventory()
        for sku in ("A1", "B2", "C3"):
            inv.add_stock(sku, 5)
        orders = []
        for index, (sku, price) in enumerate((("A1", "1.00"), ("B2", "7.00"), ("C3", "4.00"))):
            order = Order(f"o{index}", inv)
            order.add_item(product(sku, price, name=sku), 1)
            orders.append(order)
        self.assertEqual(
            report.top_products(orders, 2),
            [("B2", Decimal("7.00")), ("C3", Decimal("4.00"))],
        )

    def test_plain_csv_rows_end_with_crlf(self):
        self.assertEqual(report.to_csv([["x", "1"]]), "x,1\r\n")


if __name__ == "__main__":
    unittest.main()
