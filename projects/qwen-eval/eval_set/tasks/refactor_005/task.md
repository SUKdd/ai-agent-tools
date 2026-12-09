`a.py` 与 `b.py` 里各写了一份一模一样的 `normalize`，请消除重复：

- 新建 `common.py`，把 `normalize(text)` 定义在那里，行为不变。
- `a.py`、`b.py` 改为从 `common` 导入 `normalize`，各自不得再出现 `def normalize`。
- 两个文件原有的其它函数（`key_of` / `is_same`）行为保持不变。
