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
import slugs
expect("slugify 就位", callable(getattr(slugs, "slugify", None)), True)
expect("slugify 行为", slugs.slugify("Hello, World!"), "hello-world")
import app
expect("page_title 行为", app.page_title("Hello World"), "Hello World")
expect("app.py 不再定义 slugify", "def slugify" not in src("app.py"), True)
expect("app.py 从 slugs 导入", "from slugs import" in src("app.py"), True)
r = run("main.py")
expect("main.py 输出", r.stdout.strip(), "Hello World")

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")
