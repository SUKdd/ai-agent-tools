# -*- coding: utf-8 -*-
import subprocess, sys, pathlib, json, hashlib
ws = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
sys.path.insert(0, str(ws))
fails = []


def expect(name, got, want):
    if got != want:
        fails.append("%s: 期望 %r，实际 %r" % (name, want, got))


def src(name):
    p = ws / name
    return p.read_text(encoding="utf-8") if p.is_file() else ""


def run(*args):
    r = subprocess.run([sys.executable, str(ws / args[0])] + [str(a) for a in args[1:]],
                       cwd=str(ws), capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r
import common
expect("None", common.is_empty(None), True)
expect("空串", common.is_empty(''), True)
expect("空列表", common.is_empty([]), True)
expect("空字典", common.is_empty({}), True)
expect("0 不算空", common.is_empty(0), False)
expect("非空串", common.is_empty('a'), False)
expect("x.py 不再定义", "def is_empty" not in src("x.py"), True)
expect("y.py 不再定义", "def is_empty" not in src("y.py"), True)
import x, y
expect("first_or_none", x.first_or_none([None, '', 'a']), 'a')
expect("count_non_empty", y.count_non_empty([None, 'a', 0]), 2)

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")
