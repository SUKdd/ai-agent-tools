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
(ws / "_in.txt").write_text("a\nb\na\nc\nb\n", encoding="utf-8")
r = run("dedup_lines.py", "_in.txt", "_out.txt")
expect("返回码", r.returncode, 0)
got = (ws / "_out.txt").read_text(encoding="utf-8")
expect("去重保序", got, "a\nb\nc\n")

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")
