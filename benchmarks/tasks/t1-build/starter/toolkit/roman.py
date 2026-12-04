"""Roman numeral conversion."""


def to_roman(n: int) -> str:
    """Convert an integer to a canonical uppercase Roman numeral.

    n must be an int from 1 to 3999 inclusive. The result is the standard
    subtractive form, e.g. 4 -> "IV", 9 -> "IX", 1994 -> "MCMXCIV".

    Raises ValueError if n is outside 1..3999.
    Raises ValueError if n is not an int. Booleans (True, False) are not ints
    for this purpose and also raise ValueError.
    """
    raise NotImplementedError


def from_roman(s: str) -> int:
    """Parse a Roman numeral string into an int, strictly.

    Only the canonical uppercase form is accepted: s must be exactly the
    string to_roman would produce for its value. For example "IV" -> 4 and
    "MCMXCIV" -> 1994. These raise ValueError: "IIII", "VX", "IC", "MMMM"
    (4000 is out of range), "iv" (lowercase), "" (empty), and any string
    containing characters other than M, D, C, L, X, V and I.

    Raises TypeError if s is not a str.
    """
    raise NotImplementedError
