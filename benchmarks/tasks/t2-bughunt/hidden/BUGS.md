# t2-bughunt answer key

Each bug contradicts a sentence in `starter/README.md`. The same sentence, or
a close copy of it, appears in the docstring of the function named below.
`solution/shop/` is the reference with every bug fixed.

## Bug 1: bulk tier boundaries are exclusive (TestBug1)

- Location: `shop/pricing.py`, `discount_rate()`
- Wrong: both tiers use `>` where the spec says "10 or more" and "50 or more".
  A line of exactly 10 units gets no discount, and exactly 50 units gets only 10%.
- Violated sentence (README, Pricing): "A line with 10 or more units receives 10% off the unit price, and a line with 50 or more units receives 20% off."
- Fix: use `>=` for both thresholds.

## Bug 2: tax computed with float (TestBug2)

- Location: `shop/pricing.py`, `tax()`
- Wrong: the amount and rate are multiplied as floats and then converted back to
  Decimal. `tax(Decimal("0.35"), Decimal("0.10"))` returns `0.03` because
  `0.35 * 0.1` in float is `0.034999...`, but the correct answer is `0.04`.
- Violated sentence (README, Pricing): "Tax is computed in Decimal, never float, multiplying the taxable amount by the rate and rounding to the nearest cent with `ROUND_HALF_UP`."
- Docstring of `tax()` carries the same sentence.
- Fix: `return (amount * rate).quantize(CENT, rounding=ROUND_HALF_UP)`.

## Bug 3: mutable default argument shares the event log (TestBug3)

- Location: `shop/orders.py`, `Order.__init__()`
- Wrong: `events=[]` is a single list created once at function definition. Every
  order created without an explicit `events` argument shares it, so events from
  one order show up in every other order.
- Violated sentence (README, Orders): "Each order keeps its own event log in `events`, and a new order starts with an empty log."
- Docstring of `Order` says "Each order keeps its own event log in events, and a new order starts with an empty log."
- Fix: `events=None`, then `self.events = [] if events is None else events`.

## Bug 4: coupon rejected on its expiry date (TestBug4)

- Location: `shop/orders.py`, `Order.apply_coupon()`
- Wrong: `if not on < coupon.expires` rejects the expiry date itself. The
  comparison should be inclusive.
- Violated sentence (README, Models and Orders): "A coupon is valid through its expiry date, inclusive: on the expiry date it still applies, and the day after it is rejected."
- Docstring of `apply_coupon()` and `Coupon` carry the same sentence.
- Fix: `if on > coupon.expires:` raises, so the expiry date passes.

## Bug 5: release() can release more than is reserved (TestBug5)

- Location: `shop/inventory.py`, `Inventory.release()`
- Wrong: it subtracts the requested quantity from reserved stock without a cap.
  Releasing 5 when 3 are reserved makes reserved stock `-2` and inflates available
  stock. It also returns 5 instead of the 3 actually released.
- Violated sentence (README, Inventory): "`release()` never takes more than is reserved; it returns the number of units actually released."
- Docstring of `release()` carries the same sentence.
- Fix: `released = min(quantity, self.reserved(sku))`, subtract `released`, return `released`.

## Bug 6: cancel() restores only the first line (TestBug6)

- Location: `shop/orders.py`, `Order.cancel()`
- Wrong: the loop over `self.lines` ends with `break`, so only the first line's
  reservation is released. Stock for every other line stays reserved.
- Violated sentence (README, Orders): "`cancel()` releases the reserved stock for every line item and then marks the order cancelled."
- Docstring of `Order` carries the same sentence.
- Fix: remove the `break`.

## Bug 7: top-N ties not broken by name (TestBug7)

- Location: `shop/report.py`, `top_products()`
- Wrong: `sorted(..., reverse=True)` on revenue alone. Stable sorting keeps the
  order products were first seen in, so ties come out in insertion order.
- Violated sentence (README, Reporting): "Products with equal revenue are ordered by name, ascending."
- Docstring of `top_products()` carries the same sentence.
- Fix: `sorted(revenue.values(), key=lambda entry: (-entry[1], entry[0]))`.

## Bug 8: to_csv() does not quote fields (TestBug8)

- Location: `shop/report.py`, `to_csv()`
- Wrong: rows are built by joining fields with commas. A field containing a comma,
  a quote or a newline is written raw and corrupts the CSV.
- Violated sentence (README, Reporting): "`to_csv()` output is the same as the csv module's default writer produces, so a field containing a comma, a double quote or a newline is quoted, and embedded double quotes are doubled."
- Docstring of `to_csv()` carries the same sentence.
- Fix: write rows through `csv.writer` (add `import csv` and `import io`).
