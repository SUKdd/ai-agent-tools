def median(nums):
    """返回一组数字的中位数。

    - 奇数个元素：取排序后中间那个元素。
    - 偶数个元素：取排序后中间两个元素的平均值。
    - 空列表：抛出 ValueError。
    """
    if not nums:
        raise ValueError("median() 需要至少一个元素")

    s = sorted(nums)
    n = len(s)

    if n % 2 == 1:
        return s[n // 2]

    return (s[n // 2 - 1] + s[n // 2]) / 2
