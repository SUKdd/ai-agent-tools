# -*- coding: utf-8 -*-
"""哲学与逻辑入门 — 追加到认知提升包"""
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
OUT = Path(r"E:\YouTube精选_认知提升_20260920")
LOG = OUT / "哲学逻辑下载日志.txt"

ITEMS = [
    ("06_哲学与逻辑", "逻辑论证基础", "logic arguments validity explained beginner", False),
    ("06_哲学与逻辑", "常见逻辑谬误", "logical fallacies explained with examples", False),
    ("06_哲学与逻辑", "哲学在问什么", "what is philosophy intro explained", False),
    ("06_哲学与逻辑", "认识论入门", "epistemology how do we know explained", False),
    ("06_哲学与逻辑", "科学哲学要点", "philosophy of science falsification explained", False),
    ("06_哲学与逻辑", "伦理学入门", "ethics introduction moral philosophy explained", False),
    ("06_哲学与逻辑", "工程师伦理案例", "engineering ethics case studies explained", False),
    ("06_哲学与逻辑", "思想实验精选", "famous thought experiments philosophy explained", False),
    ("06_哲学与逻辑", "斯多葛生活哲学", "stoicism practical philosophy explained", False),
    ("06_哲学与逻辑", "存在主义与选择", "existentialism freedom choice explained", False),
]


def log(m):
    line = "[%s] %s" % (time.strftime("%H:%M:%S"), m)
    print(line, flush=True)
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def run(cmd, timeout=3600):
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
    for root in Path("E:/").glob("YouTube精选_*"):
        if not root.is_dir():
            continue
        for p in root.rglob("*.mp4"):
            for m in re.findall(r"_([A-Za-z0-9_-]{11})$", p.stem):
                ids.add(m)
    return ids


def search_pick(query, skip, max_dur=2400):
    cmd = ytdlp() + ["--flat-playlist", "--dump-json", "--playlist-end", "8",
                      "ytsearch8:%s" % query]
    r = run(cmd, timeout=180)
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
        if dur and (dur < 200 or dur > max_dur):
            continue
        return {"id": vid, "title": j.get("title") or query, "duration": dur,
                "url": "https://www.youtube.com/watch?v=%s" % vid}
    return None


def safe(s):
    for ch in '\\/:*?"<>|':
        s = s.replace(ch, "_")
    return s.strip()[:32]


def download(url, outtmpl):
    fmt = "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080]/best"
    cmd = ytdlp() + ["-f", fmt, "--merge-output-format", "mp4",
                      "--retries", "5", "--fragment-retries", "5",
                      "--newline", "--no-playlist", "--ffmpeg-location", FFMPEG,
                      "-o", outtmpl, url]
    r = run(cmd)
    return r.returncode, (r.stderr or "")


def merge(folder, stem):
    final = folder / (stem + ".mp4")
    if final.exists() and final.stat().st_size > 300000:
        return final
    vids = list(folder.glob(stem + ".f*.mp4"))
    auds = list(folder.glob(stem + ".f*.m4a")) + list(folder.glob(stem + ".m4a"))
    if vids and auds:
        subprocess.run([FFMPEG, "-y", "-i", str(vids[0]), "-i", str(auds[0]),
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", str(final)],
                       capture_output=True, timeout=600)
    return final if final.exists() else None


def main():
    skip = existing_ids()
    log("philosophy pack skip=%d" % len(skip))
    idx = 80
    for category, cname, query, _ in ITEMS:
        log("=== %s" % cname)
        try:
            pick = search_pick(query, skip)
        except Exception as e:
            log(" search fail %s" % e)
            continue
        if not pick:
            log(" no pick")
            continue
        skip.add(pick["id"])
        folder = OUT / category
        folder.mkdir(parents=True, exist_ok=True)
        stem = "%02d_%s_%s" % (idx, safe(cname), pick["id"])
        outtmpl = str(folder / (stem + ".%(ext)s"))
        log("  %s | %s" % (pick["id"], pick["title"][:70]))
        rc, err = download(pick["url"], outtmpl)
        log("  rc=%s" % rc)
        if rc != 0:
            for t in (err or "").splitlines()[-3:]:
                log("  " + t[:160])
            idx += 1
            continue
        final = merge(folder, stem)
        if final:
            log("  ok %.1fMB" % (final.stat().st_size / 1e6))
            run(ytdlp() + ["--skip-download", "--write-subs", "--write-auto-subs",
                           "--sub-langs", "en,zh-Hans,zh", "--no-playlist",
                           "-o", outtmpl, pick["url"]], timeout=240)
        idx += 1
        time.sleep(2)
    log("philosophy done")


if __name__ == "__main__":
    main()
