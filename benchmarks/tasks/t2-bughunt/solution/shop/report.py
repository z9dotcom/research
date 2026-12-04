"""Sales reports over a collection of orders."""

import csv
import io
from decimal import Decimal

from . import pricing


def _sold_lines(orders):
    """Yield (line, line_total) for every line of every order that is not cancelled."""
    for order in orders:
        if order.status == "cancelled":
            continue
        for line in order.lines:
            yield line, pricing.line_total(line.product, line.quantity)


def sales_by_category(orders):
    """Map each product category to its revenue.

    Revenue is the sum of line totals from orders that are not cancelled. Coupon discounts and tax are not included.
    """
    totals = {}
    for line, amount in _sold_lines(orders):
        category = line.product.category
        totals[category] = totals.get(category, Decimal("0")) + amount
    return totals


def top_products(orders, n):
    """Return up to n (name, revenue) pairs for products, highest revenue first.

    Products with equal revenue are ordered by name, ascending. n must not be negative.
    """
    if n < 0:
        raise ValueError("n must not be negative")
    revenue = {}
    for line, amount in _sold_lines(orders):
        entry = revenue.setdefault(line.product.sku, [line.product.name, Decimal("0")])
        entry[1] += amount
    ranked = sorted(revenue.values(), key=lambda entry: (-entry[1], entry[0]))
    return [(name, total) for name, total in ranked[:n]]


def to_csv(rows):
    """Render rows of fields as CSV text.

    Fields are converted with str(). to_csv() output is the same as the csv module's default writer produces, so a field containing a comma, a double quote or a newline is quoted, and embedded double quotes are doubled.
    """
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    for row in rows:
        writer.writerow([str(field) for field in row])
    return buffer.getvalue()
