"""Simple boolean string parsing with strict validation."""

_TRUE_VALUES = frozenset({'true', '1', 'yes'})
_FALSE_VALUES = frozenset({'false', '0', 'no'})


def parse_bool(s):
    """Parse a string into a bool.

    Surrounding whitespace is stripped and matching is case-insensitive:
    ``true``/``1``/``yes`` -> ``True``; ``false``/``0``/``no`` -> ``False``.

    Any other input (including the empty string) raises ``ValueError``.
    """
    if not isinstance(s, str):
        raise ValueError('expected a string, got {!r}'.format(type(s).__name__))

    value = s.strip().lower()

    if value in _TRUE_VALUES:
        return True
    if value in _FALSE_VALUES:
        return False

    raise ValueError('invalid boolean string: {!r}'.format(s))
