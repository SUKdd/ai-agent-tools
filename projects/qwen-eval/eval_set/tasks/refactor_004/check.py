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
import utils
expect("新名存在", callable(getattr(utils, "total", None)), True)
expect("旧名已消失", hasattr(utils, "calc_total"), False)
expect("行为不变", utils.total([{"price": 2, "qty": 3}, {"price": 5, "qty": 1}]), 11)
expect("app.py 已改用新名", "calc_total" not in src("app.py"), True)
import app
expect("invoice 行为", app.invoice([{"price": 2, "qty": 3}]), {"total": 6, "n": 1})

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")
