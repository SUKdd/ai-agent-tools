from slugs import slugify


def page_title(text):
    return slugify(text).replace('-', ' ').title()
