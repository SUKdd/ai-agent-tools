# -*- coding: utf-8 -*-
"""高数补强：二重积分 + 数列（含信号课相关离散序列）"""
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
OUT = Path(r"E:\YouTube精选_高数与信号基础_20260920")
LOG = OUT / "下载日志.txt"

ITEMS = [
    # 数列基础
    ("01_数列", "什么是数列", "what is a sequence math explained", False),
    ("01_数列", "数列极限直观", "limit of a sequence explained intuitively", False),
    ("01_数列", "数列收敛与发散", "convergent divergent sequences explained", False),
    ("01_数列", "单调有界与夹逼", "monotone bounded squeeze theorem sequences", False),
    ("01_数列", "常见数列极限例题", "sequence limit examples solved", False),
    ("01_数列", "递推数列", "recursive sequences explained math", False),
    # 信号课里的数列
    ("02_信号与离散序列", "离散时间信号与序列", "discrete time signals sequences explained", False),
    ("02_信号与离散序列", "单位脉冲与阶跃序列", "unit impulse step sequence discrete signals", False),
    ("02_信号与离散序列", "序列的卷积入门", "discrete convolution sequences explained", False),
    ("02_信号与离散序列", "差分方程与序列", "difference equations discrete sequences explained", False),
    ("02_信号与离散序列", "序列的频域视角", "sequences frequency domain DFT intuition", False),
    # 二重积分
    ("03_二重积分", "二重积分是什么", "what is a double integral explained", False),
    ("03_二重积分", "直角坐标下计算二重积分", "double integral rectangular coordinates examples", False),
    ("03_二重积分", "积分区域与累次积分", "region of integration iterated integrals explained", False),
    ("03_二重积分", "交换积分次序", "changing order of integration double integral", False),
    ("03_二重积分", "极坐标二重积分", "double integral polar coordinates explained", False),
    ("03_二重积分", "二重积分应用体积与质量", "double integral volume mass applications", False),
    ("03_二重积分", "二重积分例题精讲", "double integral practice problems solved", False),
    # 级数（信号/高数都用）
    ("04_级数入门", "数项级数是什么", "what is an infinite series math explained", False),
    ("04_级数入门", "几何级数与调和级数", "geometric harmonic series explained", False),
    ("04_级数入门", "级数收敛判别法", "series convergence tests explained", False),
    ("04_级数入门", "幂级数直观", "power series explained intuitively", False),
    ("04_级数入门", "傅里叶级数从哪来", "fourier series intuition explained", False),
]


def log(m):
    line = "[%s] %s" % (time.strftime("%H:%M:%S"), m)
    print(line, flush=True)
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def run(cmd, timeout=2400):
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
        for p in root.rglob("*"):
            if p.suffix.lower() in (".mp4", ".mkv", ".webm"):
                for m in re.findall(r"_([A-Za-z0-9_-]{11})$", p.stem):
                    ids.add(m)
    return ids


def search_pick(query, skip):
    cmd = ytdlp() + ["--flat-playlist", "--dump-json", "--playlist-end", "8",
                      "ytsearch8:%s" % query]
    r = run(cmd, timeout=150)
    best = None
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
        dur = j.get("duration") or 9999
        # 教学片允许到 35 分钟
        if dur < 180 or dur > 2100:
            continue
        title = j.get("title") or ""
        tl = title.lower()
        # 避免明显无关
        cand = {"id": vid, "title": title, "duration": dur,
                "url": "https://www.youtube.com/watch?v=%s" % vid}
        # 略偏好标题含 integral/sequence/series
        score = 0
        for k in ("double integral", "sequence", "series", "discrete", "convolution", "polar"):
            if k in tl:
                score -= 1
        if best is None or (score, cand["duration"]) < (best["_s"], best["duration"]):
            cand["_s"] = score
            best = cand
    return best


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
    return run(cmd).returncode


def merge(folder, stem):
    final = folder / (stem + ".mp4")
    if final.exists() and final.stat().st_size > 250000:
        return final
    vids = list(folder.glob(stem + ".f*.mp4"))
    auds = list(folder.glob(stem + ".f*.m4a")) + list(folder.glob(stem + ".m4a"))
    if vids and auds:
        subprocess.run([FFMPEG, "-y", "-i", str(vids[0]), "-i", str(auds[0]),
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                        "-movflags", "+faststart", str(final)],
                       capture_output=True, timeout=400)
    return final if final.exists() else None


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    skip = existing_ids()
    log("math pack skip=%d" % len(skip))
    idx = 1
    for category, cname, query, _ in ITEMS:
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
        folder = OUT / category
        folder.mkdir(parents=True, exist_ok=True)
        stem = "%02d_%s_%s" % (idx, safe(cname), pick["id"])
        outtmpl = str(folder / (stem + ".%(ext)s"))
        log("  %s | %ss | %s" % (pick["id"], pick.get("duration"), pick["title"][:60]))
        rc = download(pick["url"], outtmpl)
        log("  rc=%s" % rc)
        if rc == 0:
            final = merge(folder, stem)
            if final:
                log("  ok %.1fMB" % (final.stat().st_size / 1e6))
                run(ytdlp() + ["--skip-download", "--write-subs", "--write-auto-subs",
                               "--sub-langs", "en,zh-Hans,zh", "--no-playlist",
                               "-o", outtmpl, pick["url"]], timeout=200)
        idx += 1
        time.sleep(1.2)
    log("math pack done")


if __name__ == "__main__":
    main()
