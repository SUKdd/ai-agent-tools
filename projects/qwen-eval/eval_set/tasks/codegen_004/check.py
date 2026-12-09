# -*- coding: utf-8 -*-
import sys, pathlib
ws = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
sys.path.insert(0, str(ws))
fails = []


def expect(name, got, want):
    if got != want:
        fails.append("%s: 期望 %r，实际 %r" % (name, want, got))
import roman
f = roman.roman_to_int
expect("III", f("III"), 3)
expect("IV", f("IV"), 4)
expect("IX", f("IX"), 9)
expect("LVIII", f("LVIII"), 58)
expect("MCMXCIV", f("MCMXCIV"), 1994)
expect("小写", f("mmxxiv"), 2024)
for bad in ("", "ABC", "ivxq"):
    try:
        f(bad)
        fails.append("%r 应当抛 ValueError" % bad)
    except ValueError:
        pass

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")
