# -*- coding: utf-8 -*-
"""验收脚本：median 缺陷修复。用法 python check.py <workspace>；exit 0 = 通过。"""
import subprocess
import sys
import pathlib

ws = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
sys.path.insert(0, str(ws))

fails = []

# 1) 自带的可见测试必须通过
r = subprocess.run([sys.executable, "test_stats.py"], cwd=str(ws),
                   capture_output=True, text=True, encoding="utf-8", errors="replace")
if r.returncode != 0:
    fails.append("test_stats.py 未通过：\n%s%s" % (r.stdout, r.stderr))

# 2) 额外隐藏用例
try:
    import stats
    m = stats.median
    cases = [([1, 2], 1.5), ([-1, 0, 1, 2], 0.5), ([2, 2], 2.0), ([10, 20, 30, 40, 50], 30)]
    for nums, want in cases:
        got = m(nums)
        if got != want:
            fails.append("median(%r): 期望 %r，实际 %r" % (nums, want, got))
    try:
        m([])
        fails.append("median([]) 应抛 ValueError")
    except ValueError:
        pass
except Exception as e:                                          # noqa: BLE001
    fails.append("额外用例执行失败：%s: %s" % (type(e).__name__, e))

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")