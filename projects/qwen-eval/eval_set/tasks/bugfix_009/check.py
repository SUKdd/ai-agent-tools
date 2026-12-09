# -*- coding: utf-8 -*-
import sys, pathlib
ws = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
sys.path.insert(0, str(ws))
fails = []


def expect(name, got, want):
    if got != want:
        fails.append("%s: 期望 %r，实际 %r" % (name, want, got))
import dicts
f = dicts.merge_dicts
a = {"x": 1, "y": 2}
b = {"y": 9, "z": 3}
expect("结果", f(a, b), {"x": 1, "y": 9, "z": 3})
expect("a 未被修改", a, {"x": 1, "y": 2})
expect("b 未被修改", b, {"y": 9, "z": 3})
expect("空 a", f({}, {"k": 1}), {"k": 1})

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")
