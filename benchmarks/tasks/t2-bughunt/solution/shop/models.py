"""Core value objects: products, order lines and coupons."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class Product:
    """A sellable item.

    The sku and name must be non-empty. unit_price must be a Decimal and must not be negative.
    """

    sku: str
    name: str
    category: str
    unit_price: Decimal

    def __post_init__(self):
        if not self.sku:
            raise ValueError("sku must not be empty")
        if not self.name:
            raise ValueError("name must not be empty")
        if not isinstance(self.unit_price, Decimal):
            raise TypeError("unit_price must be a Decimal")
        if self.unit_price < 0:
            raise ValueError("unit_price must not be negative")


@dataclass
class LineItem:
    """A product and the quantity of it on an order. The quantity must be a positive integer."""

    product: Product
    quantity: int

    def __post_init__(self):
        if isinstance(self.quantity, bool) or not isinstance(self.quantity, int):
            raise ValueError("quantity must be a positive integer")
        if self.quantity <= 0:
            raise ValueError("quantity must be a positive integer")


@dataclass(frozen=True)
class Coupon:
    """A percentage-off code.

    A coupon is valid through its expiry date, inclusive: on the expiry date it still applies,
    and the day after it is rejected.
    """

    code: str
    percent_off: Decimal
    expires: date

    def __post_init__(self):
        if not 0 < self.percent_off <= 100:
            raise ValueError("percent_off must be greater than 0 and at most 100")
