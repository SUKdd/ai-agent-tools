def is_empty(value):
    return value is None or value == '' or value == [] or value == {}


def first_or_none(items):
    for i in items:
        if not is_empty(i):
            return i
    return None
