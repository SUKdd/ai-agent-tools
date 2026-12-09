# -*- coding: utf-8 -*-
import sys, pathlib
ws = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
sys.path.insert(0, str(ws))
fails = []


def expect(name, got, want):
    if got != want:
        fails.append("%s: 期望 %r，实际 %r" % (name, want, got))
import caseconv
f = caseconv.to_snake_case
expect("小驼峰", f("camelCase"), "camel_case")
expect("缩写+词", f("HTTPServer"), "http_server")
expect("混合", f("getURLValue"), "get_url_value")
expect("已蛇形", f("already_snake"), "already_snake")
expect("全大写", f("ABC"), "abc")
expect("单字母", f("a"), "a")
expect("首字母大写", f("PascalCase"), "pascal_case")

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")
