# -*- coding: utf-8 -*-
import os, subprocess, time
YTDLP = r"D:\Download\小牛视频翻译GPU版本CUDA129\tools\py\Scripts\yt-dlp.exe"
PROXY = "http://127.0.0.1:7897"
OUT = r"E:\YouTube精选_课程考点补充_20260930"
TARGETS = {"BohmPHYiwUc": "05_检测技术_电桥与热电偶/19_热电偶原理与冷端补偿_BohmPHYiwUc",
           "RioJKiSBlyg": "08_DSP_z变换与FFT/24_FFT蝶形运算详解_RioJKiSBlyg"}
def run(cmd):
    env = os.environ.copy()
    env["HTTP_PROXY"]=PROXY; env["HTTPS_PROXY"]=PROXY; env["ALL_PROXY"]=PROXY
    return subprocess.run(cmd, capture_output=True, text=True, env=env, encoding="utf-8", errors="replace", timeout=300)
for attempt in range(12):
    alldone = True
    for vid, rel in TARGETS.items():
        base = os.path.join(OUT, rel)
        if os.path.exists(base + ".en.srt") or os.path.exists(base + ".en-orig.srt"):
            continue
        alldone = False
        cmd = [YTDLP, "--proxy", PROXY, "--skip-download", "--write-auto-subs", "--write-subs",
               "--sub-langs", "en.*", "--sub-format", "srt/vtt/best", "--sleep-requests", "12",
               "-o", base + ".%(ext)s", f"https://www.youtube.com/watch?v={vid}"]
        r = run(cmd)
        got = os.path.exists(base + ".en.srt") or os.path.exists(base + ".en-orig.srt")
        print(f"[{attempt}] {vid} got={got} rc={r.returncode}", flush=True)
        time.sleep(30)
    if alldone:
        print("ALL DONE", flush=True)
        break
else:
    print("GAVE UP after retries", flush=True)
