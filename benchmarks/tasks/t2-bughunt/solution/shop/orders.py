"""Customer orders: reserved line items, coupons, totals and cancellation."""

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from . import pricing
from .models import Coupon, LineItem

DEFAULT_TAX_RATE = Decimal("0.10")

COUPONS = {
    coupon.code: coupon
    for coupon in (
        Coupon("SAVE10", Decimal("10"), date(2026, 12, 31)),
        Coupon("VIP25", Decimal("25"), date(2027, 1, 15)),
    )
}


class Order:
    """A customer order held against one Inventory.

    Each order keeps its own event log in events, and a new order starts with an empty log.
    cancel() releases the reserved stock for every line item and then marks the order cancelled.
    """

    def __init__(self, order_id, inventory, tax_rate=DEFAULT_TAX_RATE, events=None):
        self.order_id = order_id
        self.inventory = inventory
        self.tax_rate = tax_rate
        self.events = [] if events is None else events
        self.lines = []
        self.coupon = None
        self.status = "open"

    def add_item(self, product, quantity):
        """Reserve quantity units of product and add them to the order.

        If the product is already on the order, its line quantity grows, so bulk discounts apply to the combined quantity.
        """
        if self.status != "open":
            raise ValueError("order is not open")
        self.inventory.reserve(product.sku, quantity)
        for line in self.lines:
            if line.product.sku == product.sku:
                line.quantity += quantity
                break
        else:
            self.lines.append(LineItem(product, quantity))
        self.events.append(f"added {product.sku} x{quantity}")

    def subtotal(self):
        total = Decimal("0")
        for line in self.lines:
            total += pricing.line_total(line.product, line.quantity)
        return total

    def discount(self):
        if self.coupon is None:
            return Decimal("0")
        return (self.subtotal() * self.coupon.percent_off / 100).quantize(pricing.CENT, rounding=ROUND_HALF_UP)

    def tax(self):
        return pricing.tax(self.subtotal() - self.discount(), self.tax_rate)

    def total(self):
        return self.subtotal() - self.discount() + self.tax()

    def apply_coupon(self, code, on):
        """Apply a coupon code as of the date on.

        A coupon is valid through its expiry date, inclusive: on the expiry date it still applies, and the day after it is rejected.
        """
        coupon = COUPONS.get(code)
        if coupon is None:
            raise ValueError(f"unknown coupon {code!r}")
        if self.coupon is not None:
            raise ValueError("order already has a coupon")
        if on > coupon.expires:
            raise ValueError(f"coupon {code!r} has expired")
        self.coupon = coupon
        self.events.append(f"coupon {code} applied")

    def cancel(self):
        """Cancel the order. Cancelling an order that is already cancelled does nothing."""
        if self.status == "cancelled":
            return
        for line in self.lines:
            self.inventory.release(line.product.sku, line.quantity)
        self.status = "cancelled"
        self.events.append("cancelled")
