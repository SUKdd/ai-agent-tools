from common import is_empty


def first_or_none(items):
    for i in items:
        if not is_empty(i):
            return i
    return None
