工作目录里有个小项目：`calc.py`、`main.py`、`test_calc.py`。请把模块 `calc.py` 重命名为 `mathx.py`。

要求：
- 新建 `mathx.py`（内容就是原 `calc.py` 的实现），删除 `calc.py`。
- 更新所有引用：`main.py` 改为 `from mathx import ...`。
- 测试文件也一起改：重命名为 `test_mathx.py` 并改成从 `mathx` 导入。
- 行为不变：`python main.py` 仍输出 `5 20`，`python test_mathx.py` 仍能通过。