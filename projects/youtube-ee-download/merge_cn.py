# -*- coding: utf-8 -*-
"""merge_cn.py — 把 fft_cn.txt 的中文逐行与 whisper 英文 SRT 合成双语 SRT（数量必须一致）"""
import re
import sys
from pathlib import Path

SRT = Path(r"E:\YouTube精选_课程考点补充_20260930\08_DSP_z变换与FFT\24_FFT蝶形运算详解_RioJKiSBlyg.en.srt")
CN = Path(r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\youtube_ee_download\fft_cn.txt")
OUT = Path(str(SRT).replace(".en.srt", ".bilingual.srt"))

text = SRT.read_text(encoding="utf-8-sig", errors="replace")
blocks = [b for b in re.split(r"\n\s*\n", text) if b.strip()]
cues = []
for b in blocks:
    lines = [l.strip() for l in b.strip().splitlines() if l.strip()]
    if len(lines) < 2:
        continue
    num, tim = lines[0], lines[1]
    if not re.match(r"^\d+$", num) or "-->" not in tim:
        continue
    body = " ".join(lines[2:])
    cues.append((num, tim, re.sub(r"\s+", " ", body)))

cn_lines = [l.strip() for l in CN.read_text(encoding="utf-8").splitlines() if l.strip()]
print(f"cues={len(cues)} cn_lines={len(cn_lines)}", flush=True)
if len(cues) != len(cn_lines):
    print("MISMATCH! 前3条未覆盖的cue：", flush=True)
    for i, (num, tim, body) in enumerate(cues):
        if i >= len(cn_lines):
            print(f"  cue{num}: {body[:70]}", flush=True)
    sys.exit(1)

out = []
for (num, tim, body), cn in zip(cues, cn_lines):
    out.append(f"{num}\n{tim}\n{body}\n{cn}\n")
OUT.write_text("\n".join(out), encoding="utf-8")
print(f"WROTE {OUT.name} ({len(cues)} cues)", flush=True)
