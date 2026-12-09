"""按固定长度切分列表的工具函数。"""

__all__ = ["chunk_list"]


def chunk_list(items, size):
    """把 ``items`` 按长度 ``size`` 切成若干子列表。

    参数:
        items: 待切分的序列（通常是列表）。不会被修改。
        size: 每个子列表的最大长度，必须是正整数。

    返回:
        由子列表组成的列表；最后一段不足 ``size`` 时保留剩余元素。
        ``items`` 为空时返回空列表。

    异常:
        TypeError: ``size`` 不是整数。
        ValueError: ``size <= 0``。
    """
    if isinstance(size, bool) or not isinstance(size, int):
        raise TypeError("size 必须是整数，收到: {!r}".format(size))
    if size <= 0:
        raise ValueError("size 必须是正整数，收到: {!r}".format(size))

    data = list(items)
    return [data[i:i + size] for i in range(0, len(data), size)]
