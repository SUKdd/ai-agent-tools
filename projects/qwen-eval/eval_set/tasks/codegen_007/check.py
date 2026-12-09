# -*- coding: utf-8 -*-
import sys, pathlib
ws = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
sys.path.insert(0, str(ws))
fails = []


def expect(name, got, want):
    if got != want:
        fails.append("%s: 期望 %r，实际 %r" % (name, want, got))
import wordcount
f = wordcount.word_count
expect("基本", f("Hello, hello! World."), {"hello": 2, "world": 1})
expect("空串", f(""), {})
expect("空白", f("a  b\ta"), {"a": 2, "b": 1})
expect("只有标点", f("... , !"), {})

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")
