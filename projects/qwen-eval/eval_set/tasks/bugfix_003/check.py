# -*- coding: utf-8 -*-
import sys, pathlib
ws = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
sys.path.insert(0, str(ws))
fails = []


def expect(name, got, want):
    if got != want:
        fails.append("%s: 期望 %r，实际 %r" % (name, want, got))
import avg
f = avg.average
expect("整除情况", f([1, 2, 3]), 2.0)
expect("空列表", f([]), 0.0)
expect("小数", f([1, 2]), 1.5)
expect("两数相等", f([2, 2]), 2.0)
expect("单元素", f([5]), 5.0)

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")
