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
d = ws / "_rd"
d.mkdir(exist_ok=True)
(d / "a.txt").write_text("1", encoding="utf-8")
(d / "b.txt").write_text("2", encoding="utf-8")
(d / "c.md").write_text("3", encoding="utf-8")
r = run("rename_ext.py", "_rd", ".txt", ".md")
expect("返回码", r.returncode, 0)
expect("计数", r.stdout.strip(), "2")
expect("a.md 已生成", (d / "a.md").exists(), True)
expect("b.md 已生成", (d / "b.md").exists(), True)
expect("a.txt 已消失", (d / "a.txt").exists(), False)
expect("无关文件保留", (d / "c.md").exists(), True)

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")
