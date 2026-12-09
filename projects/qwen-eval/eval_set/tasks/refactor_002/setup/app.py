import re


def slugify(text):
    s = re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')
    return s


def page_title(text):
    return slugify(text).replace('-', ' ').title()
