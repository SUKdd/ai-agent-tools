# -*- coding: utf-8 -*-
import sys, pathlib
ws = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
sys.path.insert(0, str(ws))
fails = []


def expect(name, got, want):
    if got != want:
        fails.append("%s: 期望 %r，实际 %r" % (name, want, got))
import palindrome
f = palindrome.is_palindrome
expect("经典", f("A man, a plan, a canal: Panama"), True)
expect("否", f("race a car"), False)
expect("空串", f(""), True)
expect("只有标点", f("..."), True)
expect("数字字母", f("0P"), False)
expect("中文", f("上海自来水来自海上"), True)

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")
