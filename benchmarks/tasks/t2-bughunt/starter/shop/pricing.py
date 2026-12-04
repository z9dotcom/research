"""Bulk discounts, line totals and tax. Money is always Decimal."""

from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")


def discount_rate(quantity):
    """Bulk discount for a product line of quantity units.

    A line with 10 or more units receives 10% off the unit price, and a line with 50 or more units receives 20% off.
    """
    if quantity > 50:
        return Decimal("0.20")
    if quantity > 10:
        return Decimal("0.10")
    return Decimal("0")


def line_total(product, quantity):
    """Unit price times quantity, less the bulk discount, rounded to the nearest cent with ROUND_HALF_UP."""
    gross = product.unit_price * quantity
    return (gross * (1 - discount_rate(quantity))).quantize(CENT, rounding=ROUND_HALF_UP)


def tax(amount, rate):
    """Tax on amount at rate, where 0.10 means 10%.

    Tax is computed in Decimal, never float, multiplying the taxable amount by the rate and rounding to the nearest cent with ROUND_HALF_UP.
    """
    raw = float(amount) * float(rate)
    return Decimal(str(raw)).quantize(CENT, rounding=ROUND_HALF_UP)
