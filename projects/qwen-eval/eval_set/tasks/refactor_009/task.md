把 `parse_date` 从 `main.py` 抽到新文件 `dates.py`：

- 新建 `dates.py`，定义 `parse_date(s)`，行为不变。
- `main.py` 改为从 `dates` 导入 `parse_date`，并保留 `year_of` 的原有行为。
- `main.py` 里不得再出现 `def parse_date`。
