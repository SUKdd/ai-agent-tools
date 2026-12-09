from textutils import format_name
from utils import shout


def greet(first, last):
    return "Hello, " + format_name(first, last) + " " + shout("welcome")
