# -*- coding: utf-8 -*-
import sys, pathlib
ws = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
sys.path.insert(0, str(ws))
fails = []


def expect(name, got, want):
    if got != want:
        fails.append("%s: 期望 %r，实际 %r" % (name, want, got))
import dedupe
f = dedupe.dedupe
expect("保序", f([3, 1, 3, 2, 1]), [3, 1, 2])
expect("空", f([]), [])
expect("字符串", f(["b", "a", "b"]), ["b", "a"])
expect("无重复", f([1, 2, 3]), [1, 2, 3])

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")
