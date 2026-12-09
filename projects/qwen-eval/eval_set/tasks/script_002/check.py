# -*- coding: utf-8 -*-
"""验收脚本：count_lines.py。用法 python check.py <workspace>；exit 0 = 通过。"""
import json
import subprocess
import sys
import tempfile
import pathlib

ws = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
script = ws / "count_lines.py"
if not script.is_file():
    print("count_lines.py 不存在")
    sys.exit(1)

tmp = pathlib.Path(tempfile.mkdtemp())
(tmp / "sub").mkdir()
(tmp / "a.py").write_text("1\n2\n3\n", encoding="utf-8")          # 3
(tmp / "b.py").write_text("x\ny\n", encoding="utf-8")             # 2
(tmp / "notes.txt").write_text("a\nb\nc\nd\n", encoding="utf-8")  # 4
(tmp / "sub" / "c.txt").write_text("p\nq\n", encoding="utf-8")    # 2
(tmp / "README").write_text("hi\n", encoding="utf-8")             # 1 → (none)
(tmp / "bin.dat").write_bytes(b"\xff\xfe\x00\n")                  # 1 行（不可解码，兜底）

want = {"(none)": 1, "dat": 1, "py": 5, "txt": 6}

fails = []
r = subprocess.run([sys.executable, str(script), str(tmp)], cwd=str(ws),
                   capture_output=True, text=True, encoding="utf-8", errors="replace")
if r.returncode != 0:
    fails.append("运行失败：%s%s" % (r.stdout, r.stderr))
else:
    try:
        got = json.loads(r.stdout)
    except Exception as e:                                      # noqa: BLE001
        fails.append("stdout 不是合法 JSON（%s）：%r" % (e, r.stdout[:300]))
        got = None
    if got is not None and got != want:
        fails.append("统计结果不符\n期望：%r\n实际：%r" % (want, got))

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")