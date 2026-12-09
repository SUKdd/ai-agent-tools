# -*- coding: utf-8 -*-
import sys, pathlib
ws = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
sys.path.insert(0, str(ws))
fails = []


def expect(name, got, want):
    if got != want:
        fails.append("%s: 期望 %r，实际 %r" % (name, want, got))
import flat
f = flat.flatten
expect("深嵌套", f([1, [2, [3, [4]]]]), [1, 2, 3, 4])
expect("空", f([]), [])
expect("空子列表", f([[], [1], []]), [1])
expect("元组", f((1, (2, 3))), [1, 2, 3])
expect("混合", f([1, (2, [3]), 4]), [1, 2, 3, 4])
src = [1, [2]]
f(src)
expect("不修改入参", src, [1, [2]])

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")
