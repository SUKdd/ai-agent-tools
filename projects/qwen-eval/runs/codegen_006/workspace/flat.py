"""把任意深度的 list / tuple 嵌套结构展平成一维 list。

只暴露一个函数 :func:`flatten`。实现是迭代式的（用显式栈代替递归），
因此嵌套很深时也不会触发 ``RecursionError``；同时全程只读取入参，
不会对其做任何修改。
"""

from __future__ import annotations

from typing import Any, Iterator, List

__all__ = ["flatten"]

# 只有这两种（及其子类）被当作“容器”继续展开；
# str / bytes / set / dict 等都视为标量，原样保留。
_CONTAINERS = (list, tuple)


def _walk(node: Any) -> Iterator[Any]:
    """按先后顺序产出 ``node`` 中的所有标量叶子。"""
    # 栈里存放的是“待消费的迭代器”，保证深度优先 + 原有顺序。
    stack: List[Iterator[Any]] = [iter((node,))]
    while stack:
        try:
            item = next(stack[-1])
        except StopIteration:
            stack.pop()
            continue
        if isinstance(item, _CONTAINERS):
            stack.append(iter(item))
        else:
            yield item


def flatten(nested: Any) -> List[Any]:
    """把任意深度的 list / tuple 嵌套展平成一个扁平的 list。

    参数:
        nested: 任意深度的 ``list`` / ``tuple`` 嵌套结构，叶子为标量。
            也可以直接传入一个标量，此时返回只含该标量的列表。

    返回:
        一个新的 ``list``，元素顺序与原始结构中叶子的出现顺序一致。

    说明:
        - 入参不会被修改（函数只做遍历，不做任何写操作）。
        - ``str`` / ``bytes`` 等虽然是可迭代对象，但按标量处理，不会被拆开。
        - 空容器会被自然跳过，不产生任何元素。

    示例:
        >>> flatten([1, [2, (3, 4)], [[5]], ()])
        [1, 2, 3, 4, 5]
        >>> flatten("ab")
        ['ab']
        >>> flatten([])
        []
    """
    return list(_walk(nested))
