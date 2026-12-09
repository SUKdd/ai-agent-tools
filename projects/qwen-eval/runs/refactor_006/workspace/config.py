from constants import TIMEOUT

RETRIES = 3


def describe():
    return "timeout=%d retries=%d" % (TIMEOUT, RETRIES)
