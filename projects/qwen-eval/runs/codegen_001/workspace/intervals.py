"""区间合并工具。

提供 merge_intervals：把一组 [start, end] 区间中所有重叠或相接的区间合并，
返回按 start 升序排列的新列表。原输入不会被修改。
"""

from typing import Iterable, List, Sequence

__all__ = ["merge_intervals"]


def merge_intervals(intervals: Iterable[Sequence]) -> List[List]:
    """合并所有重叠或相接的区间。

    参数:
        intervals: 由 [start, end] 二元组（list 或 tuple）组成的可迭代对象，
            可以为空，可以不排序。

    返回:
        一个新的列表，元素为 [start, end] 形式的 list，按 start 升序排列，
        且其中任意两个区间既不重叠也不相接。

    说明:
        - 相接的区间也会被合并，例如 [1, 2] 与 [2, 3] 合并为 [1, 3]。
        - 传入的列表以及其中的元素都不会被修改。

    异常:
        TypeError: 某个区间不是长度为 2 的序列，或端点不是可比较的数值。
        ValueError: 某个区间的 start 大于 end。
    """
    if intervals is None:
        raise TypeError("intervals 不能为 None")

    normalized = []
    for index, item in enumerate(intervals):
        if isinstance(item, (str, bytes)) or not isinstance(item, Sequence):
            # 允许任意可索引、可取长度的序列，但排除字符串/字节串
            try:
                pair = list(item)
            except TypeError:
                raise TypeError(
                    f"第 {index} 个元素 {item!r} 不是 [start, end] 形式的区间"
                ) from None
        else:
            pair = list(item)

        if len(pair) != 2:
            raise TypeError(
                f"第 {index} 个元素 {item!r} 长度为 {len(pair)}，应为 2"
            )

        start, end = pair
        for value in (start, end):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError(f"区间端点必须是数值，收到 {value!r}")
        if start > end:
            raise ValueError(f"区间 {pair!r} 的 start 大于 end")

        normalized.append([start, end])

    # 按 start 升序（start 相同时按 end 升序）排序副本，不触碰原数据
    normalized.sort(key=lambda pair: (pair[0], pair[1]))

    merged: List[List] = []
    for start, end in normalized:
        if merged and start <= merged[-1][1]:
            # 重叠或相接：扩展右端点
            if end > merged[-1][1]:
                merged[-1][1] = end
        else:
            merged.append([start, end])

    return merged
