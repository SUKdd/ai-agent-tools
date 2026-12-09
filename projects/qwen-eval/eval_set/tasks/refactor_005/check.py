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
import common
expect("common.normalize", common.normalize("  Hello   World "), "hello world")
expect("a.py 不再定义", "def normalize" not in src("a.py"), True)
expect("b.py 不再定义", "def normalize" not in src("b.py"), True)
import a, b
expect("key_of", a.key_of("A B"), "a_b")
expect("is_same", b.is_same(" X ", "x"), True)

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")
