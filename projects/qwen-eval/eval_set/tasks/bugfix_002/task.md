工作目录里有一个 `paginate.py`，里面的 `paginate(items, page, per_page)` 行为不对，请修复。

约定（修好后必须完全符合）：
- `page` 从 **1** 开始计数：第 1 页取前 `per_page` 条。
- 返回该页的切片列表；`page` 超出总页数时返回空列表 `[]`。
- `page < 1` 或 `per_page < 1` 时抛 `ValueError`。
- 不要修改函数签名，只改 `paginate.py`。