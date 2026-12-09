def paginate(items, page, per_page):
    """分页取数：page 从 1 开始，per_page 是每页条数。

    - page 从 1 开始计数：第 1 页取前 per_page 条。
    - 返回该页的切片列表；page 超出总页数时返回空列表 []。
    - page < 1 或 per_page < 1 时抛 ValueError。
    """
    if page < 1:
        raise ValueError("page must be >= 1, got {!r}".format(page))
    if per_page < 1:
        raise ValueError("per_page must be >= 1, got {!r}".format(per_page))

    seq = list(items)
    start = (page - 1) * per_page
    if start >= len(seq):
        return []
    return seq[start:start + per_page]
