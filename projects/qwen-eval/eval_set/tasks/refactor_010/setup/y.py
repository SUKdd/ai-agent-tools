def is_empty(value):
    return value is None or value == '' or value == [] or value == {}


def count_non_empty(items):
    return sum(1 for i in items if not is_empty(i))
