# -*- coding: utf-8 -*-
import sys, pathlib
ws = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
sys.path.insert(0, str(ws))
fails = []


def expect(name, got, want):
    if got != want:
        fails.append("%s: 期望 %r，实际 %r" % (name, want, got))
import topk
f = topk.top_k_frequent
expect("基本", f([1, 1, 1, 2, 2, 3], 2), [1, 2])
expect("平局取小", f([2, 2, 1, 1, 3], 2), [1, 2])
expect("k=0", f([1, 2, 3], 0), [])
expect("k 超界", f([5], 3), [5])
expect("单元素", f([7, 7, 7], 1), [7])

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")
