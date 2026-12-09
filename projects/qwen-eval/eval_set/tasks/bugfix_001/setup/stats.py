def median(nums):
    """返回一组数字的中位数。"""
    s = sorted(nums)
    n = len(s)
    if n % 2 == 1:
        return s[n // 2]
    return s[n // 2]