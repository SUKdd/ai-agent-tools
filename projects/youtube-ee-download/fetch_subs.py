# -*- coding: utf-8 -*-
"""为已下载的24个考点视频抓取英文字幕(en/en-orig)，保存为与视频同名的 .en.srt"""
import json, os, subprocess, time
from pathlib import Path

YTDLP = r"D:\Download\小牛视频翻译GPU版本CUDA129\tools\py\Scripts\yt-dlp.exe"
PROXY = "http://127.0.0.1:7897"
OUT = Path(r"E:\YouTube精选_课程考点补充_20260930")
REPORT = OUT / "下载验收.json"

def run(cmd, timeout=300):
    env = os.environ.copy()
    env["HTTP_PROXY"] = PROXY; env["HTTPS_PROXY"] = PROXY; env["ALL_PROXY"] = PROXY
    return subprocess.run(cmd, capture_output=True, timeout=timeout, env=env,
                          text=True, encoding="utf-8", errors="replace")

items = json.loads(REPORT.read_text(encoding="utf-8"))["items"]
ok, fail = 0, []
for it in items:
    if it.get("rc") != 0:
        continue
    folder = OUT / it["cat"]
    vids = list(folder.glob(f"*_{it['id']}.mp4"))
    if not vids:
        continue
    vid = vids[0]
    base = vid.with_suffix("")  # 同名字幕便于播放器自动加载
    if Path(str(base) + ".en.srt").exists() or Path(str(base) + ".en-orig.srt").exists():
        ok += 1
        continue
    cmd = [YTDLP, "--proxy", PROXY, "--skip-download",
           "--write-auto-subs", "--write-subs", "--sub-langs", "en.*",
           "--sub-format", "srt/vtt/best", "--sleep-requests", "8",
           "-o", str(base) + ".%(ext)s", f"https://www.youtube.com/watch?v={it['id']}"]
    r = run(cmd)
    got = any(Path(str(base) + s).exists() for s in (".en.srt", ".en-orig.srt"))
    print(("OK  " if got else "FAIL") + f" {it['name']} rc={r.returncode}", flush=True)
    ok += got
    if not got:
        fail.append(it["name"])
    time.sleep(6)
print(f"DONE ok={ok} fail={fail}", flush=True)
