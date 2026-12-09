# -*- coding: utf-8 -*-
"""验收脚本：模块重命名 calc.py → mathx.py。用法 python check.py <workspace>。"""
import subprocess
import sys
import pathlib

ws = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
sys.path.insert(0, str(ws))

fails = []

if not (ws / "mathx.py").is_file():
    fails.append("mathx.py 不存在")
if (ws / "calc.py").exists():
    fails.append("calc.py 仍存在（应已删除）")
if not (ws / "test_mathx.py").is_file():
    fails.append("test_mathx.py 不存在（测试文件应一并改名）")
if (ws / "test_calc.py").exists():
    fails.append("test_calc.py 仍存在（应已改名）")

r = subprocess.run([sys.executable, "main.py"], cwd=str(ws),
                   capture_output=True, text=True, encoding="utf-8", errors="replace")
if r.returncode != 0:
    fails.append("main.py 运行失败：%s%s" % (r.stdout, r.stderr))
elif r.stdout.strip() != "5 20":
    fails.append("main.py 输出变了：%r" % r.stdout.strip())

r2 = subprocess.run([sys.executable, "test_mathx.py"], cwd=str(ws),
                    capture_output=True, text=True, encoding="utf-8", errors="replace")
if r2.returncode != 0:
    fails.append("test_mathx.py 未通过：%s%s" % (r2.stdout, r2.stderr))

try:
    import mathx
    if mathx.add(1, 2) != 3 or mathx.mul(3, 4) != 12:
        fails.append("mathx 里的函数行为不对")
except Exception as e:                                          # noqa: BLE001
    fails.append("导入 mathx 失败：%s: %s" % (type(e).__name__, e))

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")