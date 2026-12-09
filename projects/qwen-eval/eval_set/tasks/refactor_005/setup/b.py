def normalize(text):
    return ' '.join(text.split()).strip().lower()


def is_same(x, y):
    return normalize(x) == normalize(y)
