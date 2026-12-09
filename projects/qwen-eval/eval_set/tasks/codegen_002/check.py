# -*- coding: utf-8 -*-
"""验收脚本：parse_duration。用法 python check.py <workspace>；exit 0 = 通过。"""
import sys
import pathlib

ws = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
sys.path.insert(0, str(ws))

fails = []

try:
    import duration
except Exception as e:                                          # noqa: BLE001
    print("导入 duration 失败：%s: %s" % (type(e).__name__, e))
    sys.exit(1)

f = getattr(duration, "parse_duration", None)
if not callable(f):
    print("duration.parse_duration 不存在或不可调用")
    sys.exit(1)


def expect(text, want):
    try:
        got = f(text)
    except Exception as e:                                      # noqa: BLE001
        fails.append("%r 抛错 %s: %s（期望 %r）" % (text, type(e).__name__, e, want))
        return
    if got != want:
        fails.append("%r: 期望 %r，实际 %r" % (text, want, got))


expect("", 0)
expect("   ", 0)
expect("30", 30)
expect("1h30m", 5400)
expect("1H30M", 5400)
expect("2h", 7200)
expect("1d", 86400)
expect("1h15m30s", 4530)
expect("90s", 90)

for bad in ["abc", "1x", "h", "1h30"]:
    try:
        f(bad)
        fails.append("%r 应抛 ValueError，但没有" % bad)
    except ValueError:
        pass
    except Exception as e:                                      # noqa: BLE001
        fails.append("%r 抛了 %s，期望 ValueError" % (bad, type(e).__name__))

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")