# -*- coding: utf-8 -*-
"""验收脚本：paginate 缺陷修复。用法 python check.py <workspace>；exit 0 = 通过。"""
import sys
import pathlib

ws = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
sys.path.insert(0, str(ws))

fails = []

try:
    from paginate import paginate
except Exception as e:                                          # noqa: BLE001
    print("导入 paginate 失败：%s: %s" % (type(e).__name__, e))
    sys.exit(1)

data = list(range(10))


def expect(args, want):
    try:
        got = paginate(*args)
    except Exception as e:                                      # noqa: BLE001
        fails.append("paginate%r 抛错 %s: %s（期望 %r）" % (args, type(e).__name__, e, want))
        return
    if got != want:
        fails.append("paginate%r: 期望 %r，实际 %r" % (args, want, got))


expect((data, 1, 3), [0, 1, 2])
expect((data, 2, 3), [3, 4, 5])
expect((data, 4, 3), [9])
expect((data, 5, 3), [])
expect((data, 1, 10), list(range(10)))
expect(([], 1, 3), [])

for bad in [(data, 0, 3), (data, -1, 3), (data, 1, 0), (data, 1, -2)]:
    try:
        paginate(*bad)
        fails.append("paginate%r 应抛 ValueError，但没有" % (bad,))
    except ValueError:
        pass
    except Exception as e:                                      # noqa: BLE001
        fails.append("paginate%r 抛了 %s，期望 ValueError" % (bad, type(e).__name__))

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")