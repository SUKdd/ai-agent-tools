"""按出现频率取前 k 个元素。

规则：
- 返回出现次数最多的 k 个元素组成的列表；
- 次数相同时，数值小的排在前面；
- k <= 0 时返回空列表；
- k 大于不同元素个数时，返回全部不同元素（仍按上述规则排序）。
"""

from collections import Counter

__all__ = ["top_k_frequent"]


def top_k_frequent(nums, k):
    """返回 nums 中出现次数最多的 k 个元素。

    :param nums: 可迭代的元素序列（元素需可比较大小，通常是数字）
    :param k: 需要返回的元素个数
    :return: 排序后的元素列表
    """
    if k is None or k <= 0:
        return []

    counts = Counter(nums)
    if not counts:
        return []

    # 先按出现次数降序，次数相同再按元素值升序
    ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return [value for value, _ in ordered[:k]]


if __name__ == "__main__":
    print(top_k_frequent([1, 1, 1, 2, 2, 3], 2))   # [1, 2]
    print(top_k_frequent([1], 1))                   # [1]
    print(top_k_frequent([4, 4, 1, 1, 2], 2))       # [1, 4]
    print(top_k_frequent([4, 4, 1, 1, 2], 0))       # []
    print(top_k_frequent([4, 4, 1, 1, 2], 99))      # [1, 4, 2]
    print(top_k_frequent([], 3))                    # []
