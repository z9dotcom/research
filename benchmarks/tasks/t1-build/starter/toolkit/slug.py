"""URL-friendly slug generation."""

from __future__ import annotations

import re
import unicodedata


def slugify(text: str, max_len: int | None = None, sep: str = "-") -> str:
    """Turn text into a lowercase ASCII slug.

    The steps, in order:
    1. text is NFKD-normalized and every non-ASCII character is dropped. So
       accents are removed ("Crème Brûlée" -> "creme-brulee") and characters
       with no ASCII form are dropped ("Straße" -> "strae").
    2. The result is lowercased.
    3. Every run of characters that are not ASCII letters or digits becomes
       exactly one sep, so "Hello,   World!!" -> "hello-world".
    4. Leading and trailing seps are removed.

    An empty result (for example from "" or "!!!") is "". text must be a str,
    otherwise TypeError is raised. sep must be a non-empty str, otherwise
    ValueError is raised.

    max_len, if given, must be an int of at least 1, otherwise ValueError is
    raised. If the slug from the steps above is longer than max_len, it is
    shortened. Words are the pieces separated by sep.
    - If the first word fits within max_len, the result is the longest run of
      whole leading words that fits within max_len characters, joined by sep.
      For "The quick brown fox": max_len 10 gives "the-quick", max_len 8 gives
      "the", and max_len 18 gives "the-quick-brown".
    - If the first word alone is longer than max_len, it is hard-cut to its
      first max_len characters. "Supercalifragilistic expialidocious" with
      max_len 5 gives "super".
    A shortened result never ends with sep. A slug that already fits in
    max_len is returned unchanged.
    """
    raise NotImplementedError
