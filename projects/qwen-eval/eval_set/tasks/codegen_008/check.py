# -*- coding: utf-8 -*-
import sys, pathlib
ws = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
sys.path.insert(0, str(ws))
fails = []


def expect(name, got, want):
    if got != want:
        fails.append("%s: 期望 %r，实际 %r" % (name, want, got))
import search
f = search.binary_search
expect("命中", f([1, 3, 5, 7, 9], 5), 2)
expect("未命中", f([1, 3, 5, 7, 9], 4), -1)
expect("空", f([], 1), -1)
expect("单个命中", f([1], 1), 0)
expect("单个未命中", f([1], 2), -1)
expect("重复值", f([2, 2, 2], 2) in (0, 1, 2), True)
expect("首尾", f([1, 3, 5], 1) == 0 and f([1, 3, 5], 5) == 2, True)

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")
