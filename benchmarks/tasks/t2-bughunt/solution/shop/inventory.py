"""Stock levels per SKU, with reservations held against on-hand stock."""


def _check_quantity(quantity):
    if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
        raise ValueError("quantity must be a positive integer")


class Inventory:
    """Tracks on-hand and reserved stock for each SKU.

    Available stock is on-hand stock minus reserved stock. Reservations cannot exceed available stock.
    """

    def __init__(self):
        self._on_hand = {}
        self._reserved = {}

    def on_hand(self, sku):
        return self._on_hand.get(sku, 0)

    def reserved(self, sku):
        return self._reserved.get(sku, 0)

    def available(self, sku):
        return self.on_hand(sku) - self.reserved(sku)

    def add_stock(self, sku, quantity):
        _check_quantity(quantity)
        self._on_hand[sku] = self.on_hand(sku) + quantity

    def remove_stock(self, sku, quantity):
        """Remove units from on-hand stock. Reserved units cannot be removed."""
        _check_quantity(quantity)
        if quantity > self.available(sku):
            raise ValueError(f"only {self.available(sku)} of {sku} available")
        self._on_hand[sku] = self.on_hand(sku) - quantity

    def reserve(self, sku, quantity):
        """Hold units of sku for an order."""
        _check_quantity(quantity)
        if quantity > self.available(sku):
            raise ValueError(f"only {self.available(sku)} of {sku} available")
        self._reserved[sku] = self.reserved(sku) + quantity

    def release(self, sku, quantity):
        """Return reserved units to available stock.

        release() never takes more than is reserved; it returns the number of units actually released.
        """
        _check_quantity(quantity)
        released = min(quantity, self.reserved(sku))
        self._reserved[sku] = self.reserved(sku) - released
        return released

    def low_stock(self, threshold):
        """SKUs whose available stock is at or below threshold, sorted by SKU ascending."""
        return sorted(sku for sku in self._on_hand if self.available(sku) <= threshold)
