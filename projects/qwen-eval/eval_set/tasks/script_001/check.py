# -*- coding: utf-8 -*-
"""验收脚本：find_large.py。用法 python check.py <workspace>；exit 0 = 通过。"""
import subprocess
import sys
import tempfile
import pathlib

ws = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
script = ws / "find_large.py"
if not script.is_file():
    print("find_large.py 不存在")
    sys.exit(1)

tmp = pathlib.Path(tempfile.mkdtemp())
(tmp / "a").mkdir()
(tmp / "a" / "big.bin").write_bytes(b"x" * 200)
(tmp / "a" / "mid.bin").write_bytes(b"z" * 150)
(tmp / "a" / "same1.bin").write_bytes(b"s" * 120)
(tmp / "same2.bin").write_bytes(b"s" * 120)
(tmp / "small.txt").write_bytes(b"y" * 50)
(tmp / "huge.dat").write_bytes(b"h" * 2000)

fails = []


def run(extra):
    r = subprocess.run([sys.executable, str(script), str(tmp)] + extra, cwd=str(ws),
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r


r = run(["--min-bytes", "100"])
if r.returncode != 0:
    fails.append("运行失败：%s%s" % (r.stdout, r.stderr))
else:
    got = [l for l in r.stdout.strip().splitlines() if l.strip()]
    want = ["2000\thuge.dat", "200\ta/big.bin", "150\ta/mid.bin",
            "120\ta/same1.bin", "120\tsame2.bin"]
    if got != want:
        fails.append("--min-bytes 100 输出不符\n期望：%r\n实际：%r" % (want, got))

r2 = run([])                                                   # 默认 1024
if r2.returncode != 0:
    fails.append("默认阈值运行失败：%s%s" % (r2.stdout, r2.stderr))
else:
    got2 = [l for l in r2.stdout.strip().splitlines() if l.strip()]
    if got2 != ["2000\thuge.dat"]:
        fails.append("默认阈值应只输出 huge.dat，实际：%r" % got2)

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")