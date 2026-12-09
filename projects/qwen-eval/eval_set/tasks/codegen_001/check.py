# -*- coding: utf-8 -*-
"""验收脚本：merge_intervals。用法 python check.py <workspace>；exit 0 = 通过。"""
import sys
import pathlib

ws = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
sys.path.insert(0, str(ws))

fails = []


def expect(name, got, want):
    if got != want:
        fails.append("%s: 期望 %r，实际 %r" % (name, want, got))


try:
    import intervals
except Exception as e:                                          # noqa: BLE001
    print("导入 intervals 失败：%s: %s" % (type(e).__name__, e))
    sys.exit(1)

f = getattr(intervals, "merge_intervals", None)
if not callable(f):
    print("intervals.merge_intervals 不存在或不可调用")
    sys.exit(1)

expect("空列表", f([]), [])
expect("题目示例", f([[1, 3], [2, 6], [8, 10], [15, 18]]), [[1, 6], [8, 10], [15, 18]])
expect("相接合并", f([[1, 2], [2, 3]]), [[1, 3]])
expect("未排序", f([[3, 4], [1, 2]]), [[1, 2], [3, 4]])
expect("整体包含", f([[1, 10], [2, 3], [4, 5]]), [[1, 10]])
expect("单元素", f([[7, 9]]), [[7, 9]])

src = [[5, 6], [1, 2]]
f(src)
expect("不修改入参", src, [[5, 6], [1, 2]])

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")