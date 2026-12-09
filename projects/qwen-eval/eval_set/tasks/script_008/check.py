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
d = ws / "_dd"
d.mkdir(exist_ok=True)
for n, c in [("a.txt", "same"), ("b.txt", "same"), ("c.txt", "diff"),
             ("d.txt", "same2"), ("e.txt", "same2")]:
    (d / n).write_text(c, encoding="utf-8")
r = run("find_dupes.py", "_dd")
expect("返回码", r.returncode, 0)
expect("重复组", r.stdout.strip().splitlines(), ["a.txt b.txt", "d.txt e.txt"])

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")
