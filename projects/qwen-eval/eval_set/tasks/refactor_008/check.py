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
expect("io_utils.py 已删除", (ws / "io_utils.py").exists(), False)
expect("fileio.py 存在", (ws / "fileio.py").exists(), True)
import fileio
expect("read/write 行为", callable(fileio.read_text) and callable(fileio.write_text), True)
expect("main.py 已改引用", "fileio" in src("main.py"), True)
import main
expect("roundtrip", main.roundtrip(ws / "_rt.txt", "abc"), "abc")

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")
