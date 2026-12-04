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
    if isinstance(cents, bool) or not isinstance(cents, int):
        raise TypeError("cents must be an int")
    specs = {
        "USD": ("$", 2, ",", "."),
        "EUR": ("€", 2, ".", ","),
        "GBP": ("£", 2, ",", "."),
        "JPY": ("¥", 0, ",", "."),
    }
    if not isinstance(currency, str) or currency not in specs:
        raise ValueError("unknown currency: %r" % (currency,))
    symbol, decimals, thousands, decimal = specs[currency]

    sign = "-" if cents < 0 else ""
    major, minor = divmod(abs(cents), 10 ** decimals)
    text = f"{major:,}".replace(",", thousands)
    if decimals:
        text += decimal + f"{minor:0{decimals}d}"
    return f"{sign}{symbol}{text}"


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
    if not isinstance(s, str):
        raise TypeError("s must be a str")
    specs = {
        "USD": ("$", 2, ",", "."),
        "EUR": ("€", 2, ".", ","),
        "GBP": ("£", 2, ",", "."),
        "JPY": ("¥", 0, ",", "."),
    }
    digits = "0123456789"
    negative = s.startswith("-")
    body = s[1:] if negative else s
    for code, (symbol, decimals, thousands, decimal) in specs.items():
        if not body.startswith(symbol):
            continue
        number = body[len(symbol):].replace(thousands, "")
        whole, frac = number, ""
        if decimals:
            whole, _, frac = number.partition(decimal)
            if len(frac) != decimals or any(ch not in digits for ch in frac):
                raise ValueError("invalid money string: %r" % (s,))
        if not whole or any(ch not in digits for ch in whole):
            raise ValueError("invalid money string: %r" % (s,))
        cents = int(whole) * 10 ** decimals + (int(frac) if decimals else 0)
        value = -cents if negative else cents
        if format_money(value, code) != s:
            raise ValueError("invalid money string: %r" % (s,))
        return value, code
    raise ValueError("unknown currency symbol in %r" % (s,))
