"""Convert identifiers to ``snake_case``.

The single public helper is :func:`to_snake_case`.  It understands the usual
naming conventions (``camelCase``, ``PascalCase``, ``ACRONYMWord`` mixes and
identifiers that already contain underscores) and always produces a clean
``snake_case`` result: lower-case words joined by single underscores, with no
leading, trailing or doubled underscores.

Examples:

    >>> to_snake_case("camelCase")
    'camel_case'
    >>> to_snake_case("HTTPServer")
    'http_server'
    >>> to_snake_case("getURLValue")
    'get_url_value'
    >>> to_snake_case("already_snake")
    'already_snake'
    >>> to_snake_case("ABC")
    'abc'
"""

from __future__ import annotations

import re

__all__ = ["to_snake_case"]

# Any run of characters that is not a letter/digit acts as a word separator
# (underscores, spaces, dashes, dots, ...).  Splitting on it first guarantees
# that the output never contains consecutive or dangling underscores.
_SEPARATORS_RE = re.compile(r"[^0-9A-Za-z]+")

# Boundary between a lower-case letter/digit and an upper-case letter:
#   "getURL"  -> "get_URL",  "camelCase" -> "camel_Case"
_LOWER_UPPER_RE = re.compile(r"(?<=[0-9a-z])(?=[A-Z])")

# Boundary between the end of an acronym and the start of a new word:
#   "HTTPServer" -> "HTTP_Server",  "URLValue" -> "URL_Value"
_ACRONYM_WORD_RE = re.compile(r"(?<=[A-Z])(?=[A-Z][a-z])")


def to_snake_case(name: str) -> str:
    """Return *name* converted to ``snake_case``.

    >>> to_snake_case("getURLValue")
    'get_url_value'
    >>> to_snake_case("__Weird__Name__")
    'weird_name'
    >>> to_snake_case("")
    ''

    Raises ``TypeError`` if *name* is not a string.
    """
    if not isinstance(name, str):
        raise TypeError(
            "to_snake_case() expects a str, got %s" % type(name).__name__
        )

    words = []
    for chunk in _SEPARATORS_RE.split(name):
        if not chunk:
            continue
        # Split acronyms from the following word first, then the ordinary
        # lower/digit -> upper boundaries.
        chunk = _ACRONYM_WORD_RE.sub("_", chunk)
        chunk = _LOWER_UPPER_RE.sub("_", chunk)
        words.extend(word.lower() for word in chunk.split("_") if word)

    return "_".join(words)


if __name__ == "__main__":  # pragma: no cover - manual smoke check
    for _sample in (
        "camelCase",
        "HTTPServer",
        "getURLValue",
        "already_snake",
        "ABC",
        "  __Mixed--Case_Name__ ",
    ):
        print("%-26r -> %r" % (_sample, to_snake_case(_sample)))
