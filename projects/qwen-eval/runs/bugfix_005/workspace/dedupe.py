def dedupe(items):
    """去掉重复元素，保留每个元素第一次出现的顺序。"""
    result = []
    seen = set()
    for item in items:
        try:
            if item in seen:
                continue
            seen.add(item)
        except TypeError:
            # 元素不可哈希（如 list、dict）时，退化为线性查找
            if any(item is kept or item == kept for kept in result):
                continue
        result.append(item)
    return result
