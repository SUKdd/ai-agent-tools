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
import models
expect("models.Item 存在", hasattr(models, "Item"), True)
it = models.Item("apple", 3)
expect("Item.label", it.label(), "apple x3")
expect("store.py 不再定义 Item", "class Item" not in src("store.py"), True)
expect("store.py 仍有 Store", "class Store" in src("store.py"), True)
import store
s = store.Store()
s.add(it)
s.add(models.Item("pear", 2))
expect("Store.total_qty", s.total_qty(), 5)

if fails:
    print("未通过：\n- " + "\n- ".join(fails))
    sys.exit(1)
print("全部用例通过")
