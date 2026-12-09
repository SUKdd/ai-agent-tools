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
(ws / "_in.json").write_text('{"b":1,"a":{"d":2,"c":3},"n":"\u4e2d\u6587"}', encoding="utf-8")
r = run("json_pretty.py", "_in.json", "_out.json")
expect("返回码", r.returncode, 0)
text = (ws / "_out.json").read_text(encoding="utf-8")
expect("内容等价", json.loads(text), {"b": 1, "a": {"d": 2, "c": 3}, "n": "中文"})
expect("有缩进", "\n" in text and '  "a"' in text, True)
expect("键已排序", text.index('"a"') < text.index('"b"'), True)
expect("中文未转义", "中文" in text, True)

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")
