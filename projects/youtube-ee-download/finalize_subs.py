# -*- coding: utf-8 -*-
"""finalize_subs.py — 一键收尾（幂等）：
1) 重跑 convert 生成全部电影式 ASS（clamp 截断版）
2) 全量自检时间轴重叠 -> 应为 0
3) 删除 mtime 早于 .ass 的过期烧录 _双语.mp4
4) 重跑烧录（跳过已有，只补过期的）
"""
import subprocess
import sys
from pathlib import Path

PY = sys.executable
DIR = Path(r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\youtube_ee_download")
BUILD = DIR / "build_dual_ass.py"
BURN = DIR / "burn_dual.py"
ROOT = Path(r"E:\YouTube精选_课程考点补充_20260930")


def t2sec(t):
    h, m, s = t.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def main():
    # 1) 重转
    r = subprocess.run([PY, str(BUILD), "convert"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    tail = (r.stdout or "").strip().splitlines()[-2:]
    print("CONVERT:", " | ".join(tail) if tail else (r.stderr or "")[-300:], flush=True)

    # 2) 全量重叠自检
    bad = []
    for ass in ROOT.rglob("*.ass"):
        if "双语版" in ass.name:
            continue
        evs = []
        for line in ass.read_text(encoding="utf-8-sig", errors="replace").splitlines():
            if line.startswith("Dialogue:"):
                p = line.split(":", 1)[1].split(",", 9)
                try:
                    evs.append((t2sec(p[1]), t2sec(p[2])))
                except Exception:
                    pass
        evs.sort()
        if any(evs[i + 1][0] < evs[i][1] - 1e-6 for i in range(len(evs) - 1)):
            bad.append(ass.name)
    print(f"OVERLAP_FILES={len(bad)} {bad[:5]}", flush=True)

    # 3) 删除过期烧录（mp4 早于 ass）
    stale = []
    for ass in ROOT.rglob("*.ass"):
        if "双语版" in ass.name:
            continue
        mp4 = ass.parent / (ass.stem + "_双语.mp4")
        if mp4.exists() and mp4.stat().st_mtime < ass.stat().st_mtime:
            stale.append(mp4)
    for mp4 in stale:
        mp4.unlink()
    print(f"STALE_REMOVED={len(stale)}: {[m.name for m in stale]}", flush=True)

    # 4) 补烧（burn_dual.py 跳过已存在的）
    if stale:
        r = subprocess.run([PY, str(BURN)], capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        tail = (r.stdout or "").strip().splitlines()[-2:]
        print("BURN:", " | ".join(tail) if tail else (r.stderr or "")[-300:], flush=True)
    else:
        print("BURN: none needed", flush=True)

    # 5) 最终计数
    n_mp4 = len(list(ROOT.rglob("*_双语.mp4")))
    n_ass = len([a for a in ROOT.rglob("*.ass") if "双语版" not in a.name])
    print(f"FINAL ass={n_ass} burned={n_mp4} overlap_files={len(bad)}", flush=True)


if __name__ == "__main__":
    main()
