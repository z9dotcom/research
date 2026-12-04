"""Money formatting and parsing."""


def format_money(cents: int, currency: str = "USD") -> str:
    """Format an integer amount of money as a display string.

    cents is an int holding the amount in minor units. For USD, EUR and GBP,
    100 units make one major unit, so 123456 means 1234.56. JPY has no minor
    unit, so for JPY the value is the number of yen itself. A non-int cents
    (including a bool) raises TypeError.

    currency must be one of these exact codes, otherwise ValueError is raised
    (so "usd" is unknown):
      "USD" -> "$1,234.56"   symbol before, "," thousands, "." decimal, 2 decimals
      "EUR" -> "€1.234,56"   symbol before, "." thousands, "," decimal, 2 decimals
      "GBP" -> "£1,234.56"   symbol before, "," thousands, "." decimal, 2 decimals
      "JPY" -> "¥1,235"      symbol before, "," thousands, no decimals

    A negative amount puts "-" before the symbol: format_money(-500) gives
    "-$5.00". Zero has no sign: format_money(0) gives "$0.00". Amounts below
    1000 major units have no thousands separator: format_money(5) gives "$0.05"
    and format_money(99999) gives "$999.99".
    """
    raise NotImplementedError


def parse_money(s: str) -> tuple:
    """Parse a string produced by format_money back into (cents, currency).

    This is the exact inverse of format_money for the four currencies. It
    accepts exactly the strings format_money can return and gives the pair
    (cents, currency code), for example "$1,234.56" -> (123456, "USD"),
    "€1.234,56" -> (123456, "EUR"), "-£0.99" -> (-99, "GBP") and
    "¥1,235" -> (1235, "JPY").

    Any other string raises ValueError. Examples: "1234.56" (no symbol),
    "$1234.56" (missing grouping), "¥1,235.00" (JPY has no decimals), "$-5.00"
    (the sign goes before the symbol), "5 USD", and "". A non-str argument
    raises TypeError.
    """
    raise NotImplementedError
