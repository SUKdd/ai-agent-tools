# -*- coding: utf-8 -*-
import sys, pathlib
ws = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
sys.path.insert(0, str(ws))
fails = []


def expect(name, got, want):
    if got != want:
        fails.append("%s: 期望 %r，实际 %r" % (name, want, got))
import vowels
f = vowels.count_vowels
expect("Hello", f("Hello"), 2)
expect("全大写", f("AEIOU"), 5)
expect("无元音", f("xyz"), 0)
expect("y 不算", f("Rhythm"), 0)
expect("混合", f("Programming"), 3)

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")
