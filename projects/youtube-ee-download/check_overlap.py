# -*- coding: utf-8 -*-
"""检查所有新批次 .ass 是否还有时间轴重叠"""
import re
from pathlib import Path

ROOT = Path(r"E:\YouTube精选_课程考点补充_20260930")

def t2sec(t):
    h, m, s = t.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)

total_bad = 0
files_bad = 0
for ass in sorted(ROOT.rglob("*.ass")):
    if "双语版" in ass.name:
        continue
    evs = []
    for line in ass.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        if not line.startswith("Dialogue:"):
            continue
        p = line.split(":", 1)[1].split(",", 9)
        try:
            evs.append((t2sec(p[1]), t2sec(p[2])))
        except Exception:
            pass
    evs.sort()
    bad = sum(1 for i in range(len(evs) - 1) if evs[i + 1][0] < evs[i][1] - 1e-6)
    if bad:
        files_bad += 1
        total_bad += bad
        print(f"OVERLAP {ass.name}: {bad} 对")
print(f"RESULT files_with_overlap={files_bad} total_overlap_pairs={total_bad}")
