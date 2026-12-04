import unittest
from decimal import Decimal

from shop import pricing, report
from shop.inventory import Inventory
from shop.models import Product
from shop.orders import Order


def make_product(sku="A1", name="Widget", category="tools", price="2.00"):
    return Product(sku, name, category, Decimal(price))


class ProductTests(unittest.TestCase):
    def test_valid_product_keeps_fields(self):
        product = make_product()
        self.assertEqual(product.sku, "A1")
        self.assertEqual(product.unit_price, Decimal("2.00"))

    def test_empty_sku_is_rejected(self):
        with self.assertRaises(ValueError):
            make_product(sku="")


class InventoryTests(unittest.TestCase):
    def test_reserve_reduces_available(self):
        inv = Inventory()
        inv.add_stock("A1", 5)
        inv.reserve("A1", 3)
        self.assertEqual(inv.reserved("A1"), 3)
        self.assertEqual(inv.available("A1"), 2)

    def test_reserve_beyond_available_is_rejected(self):
        inv = Inventory()
        inv.add_stock("A1", 2)
        with self.assertRaises(ValueError):
            inv.reserve("A1", 3)


class PricingTests(unittest.TestCase):
    def test_small_line_has_no_discount(self):
        self.assertEqual(pricing.line_total(make_product(), 3), Decimal("6.00"))

    def test_tax_on_whole_dollars(self):
        self.assertEqual(pricing.tax(Decimal("20.00"), Decimal("0.10")), Decimal("2.00"))


class OrderTests(unittest.TestCase):
    def test_total_is_subtotal_plus_tax(self):
        inv = Inventory()
        inv.add_stock("A1", 10)
        order = Order("o1", inv)
        order.add_item(make_product(), 3)
        self.assertEqual(order.subtotal(), Decimal("6.00"))
        self.assertEqual(order.total(), Decimal("6.60"))

    def test_cancel_returns_stock(self):
        inv = Inventory()
        inv.add_stock("A1", 10)
        order = Order("o1", inv)
        order.add_item(make_product(), 4)
        order.cancel()
        self.assertEqual(inv.available("A1"), 10)
        self.assertEqual(order.status, "cancelled")


class ReportTests(unittest.TestCase):
    def test_sales_by_category_sums_lines(self):
        inv = Inventory()
        inv.add_stock("A1", 10)
        inv.add_stock("B2", 10)
        order = Order("o1", inv)
        order.add_item(make_product("A1", "Widget", "tools", "2.00"), 2)
        order.add_item(make_product("B2", "Gadget", "toys", "5.00"), 1)
        self.assertEqual(
            report.sales_by_category([order]),
            {"tools": Decimal("4.00"), "toys": Decimal("5.00")},
        )

    def test_to_csv_plain_fields(self):
        self.assertEqual(report.to_csv([["a", "1"], ["b", "2"]]), "a,1\r\nb,2\r\n")


if __name__ == "__main__":
    unittest.main()
