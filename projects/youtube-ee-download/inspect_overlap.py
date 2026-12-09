# -*- coding: utf-8 -*-
from pathlib import Path
ROOT = Path(r"E:\YouTube精选_课程考点补充_20260930")
def t2sec(t):
    h, m, s = t.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)
for name in ("17_数字频率计闸门误差_Ld-9IeyI9KY.ass", "36_传输线反射与驻波_BSa051lWB_c.ass"):
    p = next(ROOT.rglob(name))
    evs = []
    for line in p.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        if line.startswith("Dialogue:"):
            parts = line.split(":", 1)[1].split(",", 9)
            evs.append((t2sec(parts[1]), t2sec(parts[2]), parts[9][:90]))
    evs.sort()
    print(f"== {name}")
    for i in range(len(evs) - 1):
        if evs[i + 1][0] < evs[i][1] - 1e-6:
            print(f"  A [{evs[i][0]:.2f}-{evs[i][1]:.2f}] {evs[i][2]}")
            print(f"  B [{evs[i+1][0]:.2f}-{evs[i+1][1]:.2f}] {evs[i+1][2]}")
