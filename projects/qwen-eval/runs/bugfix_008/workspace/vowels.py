VOWELS = frozenset("aeiou")


def count_vowels(s):
    """统计字符串中元音字母（a e i o u，不分大小写）的个数。

    'y' 不算元音。
    """
    n = 0
    for ch in s:
        if ch.lower() in VOWELS:
            n += 1
    return n
