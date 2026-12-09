# -*- coding: utf-8 -*-
"""把电影式双语 .ass 硬压进视频，输出 *_双语.mp4（NVENC 优先，失败回退 libx264）"""
import subprocess, sys, time
from pathlib import Path

FFMPEG = r"D:\Download\小牛视频翻译GPU版本CUDA129\tools\yt-dlp\ffmpeg.exe"
ROOT = Path(r"E:\YouTube精选_课程考点补充_20260930")

def has_nvenc():
    r = subprocess.run([FFMPEG, "-hide_banner", "-encoders"], capture_output=True, text=True, errors="replace")
    return "h264_nvenc" in (r.stdout or "")

def burn(mp4, ass, vcodec):
    dst = mp4.with_name(mp4.stem + "_双语.mp4")
    if dst.exists():
        return "skip"
    cmd = [FFMPEG, "-y", "-i", mp4.name, "-vf", f"ass={ass.name}",
           "-c:v", vcodec, "-c:a", "copy"]
    if vcodec == "h264_nvenc":
        cmd += ["-preset", "p4", "-cq", "23"]
    else:
        cmd += ["-preset", "veryfast", "-crf", "21"]
    cmd += ["-movflags", "+faststart", dst.name]
    r = subprocess.run(cmd, cwd=str(mp4.parent), capture_output=True, text=True, errors="replace")
    return "ok" if r.returncode == 0 else f"fail({r.returncode})"

vc = "h264_nvenc" if has_nvenc() else "libx264"
print(f"encoder={vc}", flush=True)
tasks = []
for ass in sorted(ROOT.rglob("*.ass")):
    if "双语版" in ass.name:
        continue
    mp4 = ass.with_suffix(".mp4")
    if mp4.exists():
        tasks.append((mp4, ass))
print(f"任务数: {len(tasks)}", flush=True)
ok = fail = skip = 0
for i, (mp4, ass) in enumerate(tasks, 1):
    try:
        st = burn(mp4, ass, vc)
    except Exception as e:
        st = f"fail({e})"
    print(f"[{i}/{len(tasks)}] {st} {mp4.stem}", flush=True)
    ok += st == "ok"; skip += st == "skip"; fail += st.startswith("fail")
print(f"DONE ok={ok} skip={skip} fail={fail}", flush=True)
