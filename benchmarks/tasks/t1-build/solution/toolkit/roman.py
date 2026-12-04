"""Roman numeral conversion."""


def to_roman(n: int) -> str:
    """Convert an integer to a canonical uppercase Roman numeral.

    n must be an int from 1 to 3999 inclusive. The result is the standard
    subtractive form, e.g. 4 -> "IV", 9 -> "IX", 1994 -> "MCMXCIV".

    Raises ValueError if n is outside 1..3999.
    Raises ValueError if n is not an int. Booleans (True, False) are not ints
    for this purpose and also raise ValueError.
    """
    if isinstance(n, bool) or not isinstance(n, int):
        raise ValueError("n must be an int")
    if not 1 <= n <= 3999:
        raise ValueError("n must be in the range 1..3999")
    table = [
        (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
        (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
        (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
    ]
    parts = []
    for value, symbol in table:
        count, n = divmod(n, value)
        parts.append(symbol * count)
    return "".join(parts)


def from_roman(s: str) -> int:
    """Parse a Roman numeral string into an int, strictly.

    Only the canonical uppercase form is accepted: s must be exactly the
    string to_roman would produce for its value. For example "IV" -> 4 and
    "MCMXCIV" -> 1994. These raise ValueError: "IIII", "VX", "IC", "MMMM"
    (4000 is out of range), "iv" (lowercase), "" (empty), and any string
    containing characters other than M, D, C, L, X, V and I.

    Raises TypeError if s is not a str.
    """
    if not isinstance(s, str):
        raise TypeError("s must be a str")
    values = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
    if not s or any(ch not in values for ch in s):
        raise ValueError("invalid Roman numeral: %r" % (s,))
    total = 0
    for i, ch in enumerate(s):
        value = values[ch]
        if i + 1 < len(s) and values[s[i + 1]] > value:
            total -= value
        else:
            total += value
    if not 1 <= total <= 3999 or to_roman(total) != s:
        raise ValueError("not a canonical Roman numeral: %r" % (s,))
    return total
