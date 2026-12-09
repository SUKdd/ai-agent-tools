把 `app.py` 里的 `slugify` 搬到新文件 `slugs.py`：

- 新建 `slugs.py`，定义 `slugify(text)`，行为与现在完全一致。
- `app.py` 改为从 `slugs` 导入 `slugify`，并保留 `page_title` 的原有行为。
- `app.py` 里不得再出现 `def slugify`。
- `main.py` 不动，它的输出必须保持不变。
