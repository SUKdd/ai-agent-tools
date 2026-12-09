from utils import format_name, shout


def greet(first, last):
    return "Hello, " + format_name(first, last) + " " + shout("welcome")