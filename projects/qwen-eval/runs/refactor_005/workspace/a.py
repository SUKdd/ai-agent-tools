from common import normalize


def key_of(text):
    return normalize(text).replace(' ', '_')
