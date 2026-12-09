# -*- coding: utf-8 -*-
import sys, pathlib
ws = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
sys.path.insert(0, str(ws))
fails = []


def expect(name, got, want):
    if got != want:
        fails.append("%s: 期望 %r，实际 %r" % (name, want, got))
import clamp
f = clamp.clamp
expect("区间内", f(5, 0, 10), 5)
expect("下越界", f(-3, 0, 10), 0)
expect("上越界", f(15, 0, 10), 10)
expect("等于下界", f(0, 0, 10), 0)
expect("等于上界", f(10, 0, 10), 10)

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")
