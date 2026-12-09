# -*- coding: utf-8 -*-
import sys, pathlib
ws = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
sys.path.insert(0, str(ws))
fails = []


def expect(name, got, want):
    if got != want:
        fails.append("%s: 期望 %r，实际 %r" % (name, want, got))
import chunk
f = chunk.chunk_list
expect("整除", f([1, 2, 3, 4], 2), [[1, 2], [3, 4]])
expect("有余数", f([1, 2, 3, 4, 5], 2), [[1, 2], [3, 4], [5]])
expect("空列表", f([], 3), [])
expect("size 大于长度", f([1, 2], 5), [[1, 2]])
expect("size 等于长度", f([1, 2, 3], 3), [[1, 2, 3]])
try:
    f([1], 0)
    fails.append("size=0 应当抛 ValueError")
except ValueError:
    pass
src = [1, 2, 3]
f(src, 2)
expect("不修改入参", src, [1, 2, 3])

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")
