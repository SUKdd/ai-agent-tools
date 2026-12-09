# -*- coding: utf-8 -*-
import sys, pathlib
ws = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
sys.path.insert(0, str(ws))
fails = []


def expect(name, got, want):
    if got != want:
        fails.append("%s: 期望 %r，实际 %r" % (name, want, got))
import prime
f = prime.is_prime
expect("1", f(1), False)
expect("0", f(0), False)
expect("负数", f(-5), False)
expect("2", f(2), True)
expect("9", f(9), False)
expect("13", f(13), True)
expect("25", f(25), False)
expect("97", f(97), True)

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")
