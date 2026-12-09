# -*- coding: utf-8 -*-
import sys, pathlib
ws = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
sys.path.insert(0, str(ws))
fails = []


def expect(name, got, want):
    if got != want:
        fails.append("%s: 期望 %r，实际 %r" % (name, want, got))
import boolparse
f = boolparse.parse_bool
expect("true", f("true"), True)
expect("FALSE", f("FALSE"), False)
expect("带空格 1", f(" 1 "), True)
expect("0", f("0"), False)
expect("Yes", f("Yes"), True)
expect("no", f("no"), False)
for bad in ("", "maybe", "2"):
    try:
        f(bad)
        fails.append("%r 应当抛 ValueError" % bad)
    except ValueError:
        pass

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")
