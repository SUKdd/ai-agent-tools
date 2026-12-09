# -*- coding: utf-8 -*-
import subprocess, sys, pathlib, json, hashlib
ws = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
sys.path.insert(0, str(ws))
fails = []


def expect(name, got, want):
    if got != want:
        fails.append("%s: 期望 %r，实际 %r" % (name, want, got))


def src(name):
    p = ws / name
    return p.read_text(encoding="utf-8") if p.is_file() else ""


def run(*args):
    r = subprocess.run([sys.executable, str(ws / args[0])] + [str(a) for a in args[1:]],
                       cwd=str(ws), capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r
import constants
expect("constants.TIMEOUT", constants.TIMEOUT, 30)
import config
expect("config.TIMEOUT", config.TIMEOUT, 30)
expect("config.RETRIES", config.RETRIES, 3)
expect("describe 不变", config.describe(), "timeout=30 retries=3")
expect("config.py 已改为导入", "from constants import TIMEOUT" in src("config.py"), True)
expect("config.py 不再硬编码", "TIMEOUT = 30" not in src("config.py"), True)

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")
