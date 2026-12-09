# -*- coding: utf-8 -*-
"""验收脚本：跨文件重构（format_name 迁到 textutils）。用法 python check.py <workspace>。"""
import sys
import pathlib

ws = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
sys.path.insert(0, str(ws))

fails = []

if not (ws / "textutils.py").is_file():
    fails.append("textutils.py 不存在")
if (ws / "utils.py").is_file():
    src = (ws / "utils.py").read_text(encoding="utf-8", errors="replace")
    if "def format_name" in src:
        fails.append("utils.py 里仍定义着 format_name")
else:
    fails.append("utils.py 被删掉了（应保留 shout）")

# 行为不变
try:
    import app
    got = app.greet("john", "doe")
    if got != "Hello, John Doe WELCOME!":
        fails.append("app.greet 行为变了：%r" % got)
except Exception as e:                                          # noqa: BLE001
    fails.append("导入/调用 app 失败：%s: %s" % (type(e).__name__, e))

# format_name 应从 textutils 导入成功
try:
    import textutils
    if textutils.format_name("john", "doe") != "John Doe":
        fails.append("textutils.format_name 行为不对")
except Exception as e:                                          # noqa: BLE001
    fails.append("textutils 导入/调用失败：%s: %s" % (type(e).__name__, e))

# utils 不应再对外提供 format_name
try:
    from utils import format_name as _f                      # noqa: F401
    fails.append("仍然能从 utils 导入 format_name（应已迁走）")
except ImportError:
    pass

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")