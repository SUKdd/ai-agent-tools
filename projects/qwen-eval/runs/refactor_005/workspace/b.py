from common import normalize


def is_same(x, y):
    return normalize(x) == normalize(y)
