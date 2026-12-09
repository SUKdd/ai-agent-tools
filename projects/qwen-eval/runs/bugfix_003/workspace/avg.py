def average(nums):
    """返回列表的浮点平均值；空列表返回 0.0。"""
    total = 0.0
    count = 0
    for n in nums:
        total += n
        count += 1
    if count == 0:
        return 0.0
    return total / count
