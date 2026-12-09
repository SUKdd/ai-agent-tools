工作目录里有一个小项目：`utils.py`（工具函数）和 `app.py`（调用方）。请做一次跨文件重构。

要求：
- 把 `format_name` 从 `utils.py` 搬到新模块 `textutils.py`。
- `utils.py` 里不再保留 `format_name`（也不要为了兼容再从 utils 里转发导出它），`shout` 留在 `utils.py`。
- `app.py` 改成从 `textutils` 导入 `format_name`、从 `utils` 导入 `shout`。
- 对外行为完全不变：`app.greet("john", "doe")` 仍返回 `Hello, John Doe WELCOME!`。
- 不要改动函数本身的实现逻辑。