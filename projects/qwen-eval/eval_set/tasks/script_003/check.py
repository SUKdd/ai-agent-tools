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
(ws / "_wf.txt").write_text("Apple banana apple Cherry cherry cherry\n", encoding="utf-8")
(ws / "_wf2.txt").write_text("b b a\n", encoding="utf-8")
r = run("wordfreq.py", "_wf.txt")
expect("返回码", r.returncode, 0)
expect("前3行", r.stdout.strip().splitlines(), ["cherry 3", "apple 2", "banana 1"])
r2 = run("wordfreq.py", "_wf2.txt")
expect("不足3个词", r2.stdout.strip().splitlines(), ["b 2", "a 1"])

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")
