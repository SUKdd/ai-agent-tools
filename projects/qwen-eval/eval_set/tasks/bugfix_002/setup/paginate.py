def paginate(items, page, per_page):
    """分页取数：page 从 1 开始，per_page 是每页条数。"""
    start = page * per_page
    return items[start:start + per_page]