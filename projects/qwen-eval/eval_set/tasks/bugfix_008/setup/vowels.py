def count_vowels(s):
    n = 0
    for ch in s:
        if ch == 'a' or ch == 'e':
            n += 1
    return n
