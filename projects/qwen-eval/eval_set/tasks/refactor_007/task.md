把 `store.py` 里的 `Item` 类拆到新文件 `models.py`：

- 新建 `models.py`，把 `Item` 类整体搬过去，行为不变。
- `store.py` 改为 `from models import Item`，`Store` 类仍留在 `store.py`。
- `store.py` 里不得再出现 `class Item`。
