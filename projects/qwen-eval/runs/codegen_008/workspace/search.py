"""二分查找实现。"""


def binary_search(arr, target):
    """在升序整数列表中查找 target。

    参数:
        arr: 升序排列的整数列表，可能包含重复值。
        target: 要查找的整数。

    返回:
        找到时返回 target 在 arr 中的某个下标（含重复值时不保证是第一个或最后一个）；
        未找到或 arr 为空时返回 -1。
    """
    if not arr:
        return -1

    low, high = 0, len(arr) - 1
    while low <= high:
        # 用 low + (high - low) // 2 避免大整数相加的潜在溢出问题
        mid = low + (high - low) // 2
        value = arr[mid]
        if value == target:
            return mid
        elif value < target:
            low = mid + 1
        else:
            high = mid - 1

    return -1
