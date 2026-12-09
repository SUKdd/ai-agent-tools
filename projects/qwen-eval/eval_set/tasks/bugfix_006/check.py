# -*- coding: utf-8 -*-
import sys, pathlib
ws = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
sys.path.insert(0, str(ws))
fails = []


def expect(name, got, want):
    if got != want:
        fails.append("%s: 期望 %r，实际 %r" % (name, want, got))
import words
f = words.reverse_words
expect("两句", f("hello world"), "world hello")
expect("三个词", f("a b c"), "c b a")
expect("空串", f(""), "")
expect("单句", f("one"), "one")

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")
