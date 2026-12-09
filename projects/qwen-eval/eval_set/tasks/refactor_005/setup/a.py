def normalize(text):
    return ' '.join(text.split()).strip().lower()


def key_of(text):
    return normalize(text).replace(' ', '_')
