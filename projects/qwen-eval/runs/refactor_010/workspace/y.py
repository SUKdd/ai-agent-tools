from common import is_empty


def count_non_empty(items):
    return sum(1 for i in items if not is_empty(i))
