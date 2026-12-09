from stats import median

assert median([1, 2, 3]) == 2
assert median([1, 2, 3, 4]) == 2.5
assert median([5]) == 5
assert median([3, 1, 2]) == 2

try:
    median([])
    raise AssertionError("空列表应抛 ValueError")
except ValueError:
    pass

print("test_stats 通过")