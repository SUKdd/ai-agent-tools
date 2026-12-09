`x.py` 与 `y.py` 里各写了一份一模一样的 `is_empty`，请消除重复：

- 新建 `common.py`，把 `is_empty(value)` 定义在那里，行为不变。
- `x.py`、`y.py` 改为从 `common` 导入，各自不得再出现 `def is_empty`。
- `first_or_none` / `count_non_empty` 的行为保持不变。
