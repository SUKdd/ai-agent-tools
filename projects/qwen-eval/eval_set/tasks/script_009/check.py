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
(ws / "_tl.txt").write_text("1\n2\n3\n4\n5\n", encoding="utf-8")
r = run("tail_n.py", "_tl.txt", 2)
expect("返回码", r.returncode, 0)
expect("末2行", r.stdout.strip().splitlines(), ["4", "5"])
r2 = run("tail_n.py", "_tl.txt", 10)
expect("全部", r2.stdout.strip().splitlines(), ["1", "2", "3", "4", "5"])

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")
