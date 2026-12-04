# shop

`shop` is a small inventory, pricing and order library. It is used by a
back-office tool, so the behaviour described here is the contract: the code
must do what this document says, and the public names must stay as they are.

Public names live in these modules and nowhere else:

- `shop.models`: `Product`, `LineItem`, `Coupon`
- `shop.inventory`: `Inventory`
- `shop.pricing`: `CENT`, `discount_rate`, `line_total`, `tax`
- `shop.orders`: `Order`, `COUPONS`, `DEFAULT_TAX_RATE`
- `shop.report`: `sales_by_category`, `top_products`, `to_csv`

## Models

A `Product` has a `sku`, a `name`, a `category` and a `unit_price`. The `sku`
and `name` must be non-empty strings. `unit_price` must be a `Decimal`, never a
`float`, and must not be negative; a `ValueError` is raised otherwise.

A `LineItem` holds a `product` and a `quantity`. The quantity must be a positive
integer; a `ValueError` is raised otherwise.

A `Coupon` has a `code`, a `percent_off` (a `Decimal` greater than 0 and at most
100) and an `expires` date. A coupon is valid through its expiry date, inclusive:
on the expiry date it still applies, and the day after it is rejected.

## Inventory

`Inventory()` tracks stock for each SKU. It has two quantities per SKU:
on-hand stock, and reserved stock that is held for open orders. Available stock
is on-hand stock minus reserved stock. Quantities passed to any method must be
positive integers; a `ValueError` is raised otherwise.

- `add_stock(sku, quantity)` increases on-hand stock.
- `remove_stock(sku, quantity)` decreases on-hand stock. Reserved units cannot be
  removed, so a `ValueError` is raised if fewer than `quantity` units are available.
- `reserve(sku, quantity)` holds units for an order. A `ValueError` is raised if
  fewer than `quantity` units are available.
- `release(sku, quantity)` returns reserved units to available stock.
  `release()` never takes more than is reserved; it returns the number of units
  actually released.
- `on_hand(sku)`, `reserved(sku)` and `available(sku)` report the three numbers.
  Unknown SKUs report zero.
- `low_stock(threshold)` returns the SKUs whose available stock is at or below
  `threshold`, sorted by SKU ascending.

## Pricing

`shop.pricing` holds the money rules. Money is always `Decimal`.

Bulk discounts are applied per product line, using the quantity of that line.
A line with 10 or more units receives 10% off the unit price, and a line with 50
or more units receives 20% off. Smaller lines receive no discount.
`discount_rate(quantity)` returns the rate as a `Decimal`: `0`, `0.10` or `0.20`.

`line_total(product, quantity)` is the unit price times the quantity, less the
bulk discount, rounded to the nearest cent with `ROUND_HALF_UP`. `CENT` is
`Decimal("0.01")`.

`tax(amount, rate)` gives the tax on `amount` at `rate`, where `0.10` means 10%.
Tax is computed in Decimal, never float, multiplying the taxable amount by the
rate and rounding to the nearest cent with `ROUND_HALF_UP`.

## Orders

An `Order(order_id, inventory, tax_rate=DEFAULT_TAX_RATE, events=None)` belongs to
one `Inventory`. `DEFAULT_TAX_RATE` is `Decimal("0.10")`. Each order keeps its own
event log in `events`, and a new order starts with an empty log. Events are
plain strings, one for each item added, coupon applied and cancellation.

- `add_item(product, quantity)` reserves `quantity` units of `product` in the
  inventory and adds them to the order. If the product is already on the order,
  the existing line's quantity grows, so bulk discounts apply to the combined
  quantity. Adding items to an order that is not open raises `ValueError`.
- `subtotal()` is the sum of the `line_total` of every line.
- `discount()` is the coupon's percentage of the subtotal, rounded to the nearest
  cent with `ROUND_HALF_UP`. It is zero when there is no coupon.
- `tax()` is the tax on the subtotal less the discount, at the order's `tax_rate`.
- `total()` is the subtotal, less the discount, plus the tax.
- `apply_coupon(code, on)` applies a coupon as of the date `on`. A coupon is valid
  through its expiry date, inclusive: on the expiry date it still applies, and the
  day after it is rejected. An unknown code, an expired code, or a second coupon on
  the same order raises `ValueError`. Codes are looked up in `COUPONS`.
- `cancel()` releases the reserved stock for every line item and then marks the
  order cancelled. Cancelling an order that is already cancelled does nothing.

`COUPONS` maps each code to its `Coupon`:

| Code    | Percent off | Expires    |
|---------|-------------|------------|
| SAVE10  | 10          | 2026-12-31 |
| VIP25   | 25          | 2027-01-15 |

## Reporting

`shop.report` summarises orders. Only orders that are not cancelled count.
Revenue is the sum of line totals, so coupon discounts and tax are not included.

- `sales_by_category(orders)` returns a dict mapping each product category to its
  revenue.
- `top_products(orders, n)` returns up to `n` `(name, revenue)` pairs for products,
  highest revenue first. Products with equal revenue are ordered by name, ascending.
  `n` must not be negative; a `ValueError` is raised otherwise.
- `to_csv(rows)` renders rows of fields as CSV text. Fields are converted with
  `str()`. `to_csv()` output is the same as the csv module's default writer
  produces, so a field containing a comma, a double quote or a newline is quoted,
  and embedded double quotes are doubled. Rows end with `\r\n`.

## Running the tests

The visible tests live in `tests/`. From the project root, run:

    python3 -m unittest discover -s tests
