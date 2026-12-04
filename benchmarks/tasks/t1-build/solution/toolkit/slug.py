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
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    if not isinstance(sep, str) or sep == "":
        raise ValueError("sep must be a non-empty str")
    if max_len is not None:
        if isinstance(max_len, bool) or not isinstance(max_len, int) or max_len < 1:
            raise ValueError("max_len must be an int of at least 1")

    normalized = unicodedata.normalize("NFKD", text)
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii").lower()
    words = [word for word in re.split(r"[^a-z0-9]+", ascii_text) if word]
    slug = sep.join(words)
    if max_len is None or len(slug) <= max_len:
        return slug

    kept = []
    length = 0
    for word in words:
        added = len(word) if not kept else len(sep) + len(word)
        if length + added > max_len:
            break
        kept.append(word)
        length += added
    if kept:
        return sep.join(kept)
    return words[0][:max_len]
