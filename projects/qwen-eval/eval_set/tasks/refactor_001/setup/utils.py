def format_name(first, last):
    return ("%s %s" % (first, last)).strip().title()


def shout(text):
    return text.upper() + "!"