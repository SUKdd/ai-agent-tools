# -*- coding: utf-8 -*-
"""最后冲刺：用剩余约15G流量，优先1080p多下几支自然+专业课。"""
import json
import os
import re
import subprocess
import time
from pathlib import Path

YTDLP = r"D:\Download\小牛视频翻译GPU版本CUDA129\tools\py\Scripts\yt-dlp.exe"
FFMPEG = r"D:\Download\小牛视频翻译GPU版本CUDA129\tools\yt-dlp\ffmpeg.exe"
PROXY = "http://127.0.0.1:7897"
COOKIES = r"C:\Users\SKDD\youtube_cookies.txt"
OUT_N = Path(r"E:\YouTube精选_自然与荒野_20260917")
OUT_E = Path(r"E:\YouTube精选_电子信息_进阶_20260917")
LOG = OUT_N / "最后冲刺日志.txt"

ITEMS = [
    # 自然/求生 — 1080p 省流量多下
    (OUT_N, "02_荒野求生", "野外净水与取食", "wilderness water purification foraging bushcraft", False),
    (OUT_N, "02_荒野求生", "生火与炊事技巧", "bushcraft fire cooking camp skills short", False),
    (OUT_N, "02_荒野求生", "荒野取材制工具", "wilderness tools from nature bushcraft", False),
    (OUT_N, "03_自然旅行", "葡萄牙海岸 4K", "portugal coast algarve 4k nature short", True),
    (OUT_N, "03_自然旅行", "克罗地亚海岸 4K", "croatia adriatic coast 4k nature short", True),
    (OUT_N, "05_观鸟与动物", "蜂鸟与小型鸟类 4K", "hummingbirds small birds 4k wildlife short", True),
    (OUT_N, "05_观鸟与动物", "企鹅与极地动物", "penguins antarctic wildlife short", False),
    (OUT_N, "01_自然纪录片", "洞穴与地下河", "cave underground river nature documentary short", False),
    (OUT_N, "04_露营与户外", "溪边木屋小憩", "cabin creek camping outdoor relaxing short", False),
    # 专业课
    (OUT_E, "08_机器学习与电子", "梯度下降直观", "gradient descent explained visually", False),
    (OUT_E, "07_嵌入式进阶", "看门狗定时器", "watchdog timer embedded systems explained", False),
    (OUT_E, "03_通信系统", "LDPC与Turbo码简介", "LDPC turbo codes explained communication", False),
    (OUT_E, "02_电磁场进阶", "史密斯圆图入门", "smith chart explained beginner", False),
    (OUT_E, "04_数字逻辑与体系结构", "缓存一致性入门", "cache coherence MESI explained", False),
    (OUT_E, "12_科研与英语", "如何做文献综述", "how to write literature review research", False),
]


def log(m):
    line = "[%s] %s" % (time.strftime("%H:%M:%S"), m)
    print(line, flush=True)
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def run(cmd, timeout=5400):
    env = os.environ.copy()
    env["HTTP_PROXY"] = PROXY
    env["HTTPS_PROXY"] = PROXY
    env["ALL_PROXY"] = PROXY
    env["PYTHONIOENCODING"] = "utf-8"
    return subprocess.run(cmd, capture_output=True, timeout=timeout, env=env,
                          text=True, encoding="utf-8", errors="replace")


def ytdlp():
    return [YTDLP, "--proxy", PROXY, "--no-update",
            "--js-runtimes", r"node:C:\Program Files\nodejs",
            "--remote-components", "ejs:github",
            "--cookies", COOKIES]


def existing_ids():
    ids = set()
    for root in (OUT_N, OUT_E):
        if not root.exists():
            continue
        for p in root.rglob("*.mp4"):
            for m in re.findall(r"_([A-Za-z0-9_-]{11})$", p.stem):
                ids.add(m)
    return ids


def search_pick(query, skip, max_dur=2200):
    cmd = ytdlp() + ["--flat-playlist", "--dump-json", "--playlist-end", "8",
                      "ytsearch8:%s" % query]
    r = run(cmd, timeout=180)
    cands = []
    for line in (r.stdout or "").splitlines():
        if not line.startswith("{"):
            continue
        try:
            j = json.loads(line)
        except Exception:
            continue
        vid = j.get("id")
        if not vid or vid in skip:
            continue
        dur = j.get("duration") or 0
        title = j.get("title") or ""
        if "full episode" in title.lower():
            continue
        if dur and (dur < 180 or dur > max_dur):
            continue
        cands.append({"id": vid, "title": title, "duration": dur,
                      "url": "https://www.youtube.com/watch?v=%s" % vid,
                      "fourk": "4k" in title.lower() or "uhd" in title.lower()})
    return cands[0] if cands else None


def safe(s):
    for ch in '\\/:*?"<>|':
        s = s.replace(ch, "_")
    return s.strip()[:32]


def download(url, outtmpl, fourk):
    if fourk:
        fmt = "bestvideo[height<=2160][ext=mp4]+bestaudio[ext=m4a]/best[height<=1440]/best"
    else:
        fmt = "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080]/best"
    cmd = ytdlp() + ["-f", fmt, "--merge-output-format", "mp4",
                      "--retries", "5", "--fragment-retries", "5",
                      "--newline", "--no-playlist", "--ffmpeg-location", FFMPEG,
                      "-o", outtmpl, url]
    r = run(cmd)
    return r.returncode, (r.stderr or "")


def merge(folder, stem):
    final = folder / (stem + ".mp4")
    if final.exists() and final.stat().st_size > 400000:
        return final
    vids = list(folder.glob(stem + ".f*.mp4"))
    auds = list(folder.glob(stem + ".f*.m4a")) + list(folder.glob(stem + ".m4a"))
    if vids and auds:
        try:
            subprocess.run([FFMPEG, "-y", "-i", str(vids[0]), "-i", str(auds[0]),
                            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                            "-movflags", "+faststart", str(final)],
                           capture_output=True, timeout=900)
        except Exception as e:
            log(" merge fail %s" % e)
    return final if final.exists() else None


def main():
    skip = existing_ids()
    log("skip existing %d" % len(skip))
    idx = 50
    for root, category, cname, query, fourk in ITEMS:
        log("=== %s | %s" % (category, cname))
        try:
            pick = search_pick(query, skip)
        except Exception as e:
            log(" search fail %s" % e)
            continue
        if not pick:
            log(" no pick")
            continue
        skip.add(pick["id"])
        folder = root / category
        folder.mkdir(parents=True, exist_ok=True)
        stem = "%02d_%s_%s" % (idx, safe(cname), pick["id"])
        outtmpl = str(folder / (stem + ".%(ext)s"))
        log("  %s | %s" % (pick["id"], pick["title"][:70]))
        rc, err = download(pick["url"], outtmpl, fourk)
        log("  rc=%s" % rc)
        if rc != 0:
            for t in (err or "").splitlines()[-3:]:
                log("  " + t[:160])
            rc, err = download(pick["url"], outtmpl, False)
            log("  retry rc=%s" % rc)
            if rc != 0:
                idx += 1
                continue
        final = merge(folder, stem)
        if final:
            log("  ok %.1fMB" % (final.stat().st_size / 1e6))
            cmd = ytdlp() + ["--skip-download", "--write-subs", "--write-auto-subs",
                              "--sub-langs", "en,zh-Hans,zh", "--no-playlist",
                              "-o", outtmpl, pick["url"]]
            run(cmd, timeout=240)
        idx += 1
        time.sleep(2)
    log("final sprint done")


if __name__ == "__main__":
    main()
