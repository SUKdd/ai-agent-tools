# -*- coding: utf-8 -*-
"""额度冲刺：六大主题再深化，短视频 3-15 分钟优先"""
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
LOG = OUT / "深化拓展日志.txt"

ITEMS = [
    ("01_财商与理财", "工资到账先付自己", "pay yourself first budgeting explained", False),
    ("01_财商与理财", "需要与想要", "needs vs wants spending explained", False),
    ("01_财商与理财", "72法则估算翻倍", "rule of 72 doubling time money", False),
    ("01_财商与理财", "学生党如何开始投资", "how to start investing as a student", False),
    ("01_财商与理财", "避免常见理财骗局", "avoid financial scams beginner", False),
    ("02_思维与学习", "学习金字塔留存率", "learning pyramid retention explained", False),
    ("02_思维与学习", "费曼技巧四步实操", "feynman technique 4 steps how to", False),
    ("02_思维与学习", "如何读一本书方法", "how to read a book adler method", False),
    ("02_思维与学习", "番茄工作法原理", "pomodoro technique how it works", False),
    ("02_思维与学习", "思维导图正确用法", "mind mapping how to use effectively", False),
    ("02_思维与学习", "元认知知道自己不知道", "metacognition explained learning", False),
    ("03_情商与沟通", "I信息表达法", "I statement communication nonviolent", False),
    ("03_情商与沟通", "读懂非语言信号", "body language nonverbal communication explained", False),
    ("03_情商与沟通", "如何道歉有效", "how to apologize properly psychology", False),
    ("03_情商与沟通", "共情与同情的区别", "empathy vs sympathy explained", False),
    ("04_健康与寿命", "睡眠周期与起床", "sleep cycles wake up explained", False),
    ("04_健康与寿命", "力量训练入门原则", "strength training beginner principles", False),
    ("04_健康与寿命", "地中海饮食要点", "mediterranean diet explained health", False),
    ("04_健康与寿命", "晒太阳与昼夜节律", "circadian rhythm sunlight sleep explained", False),
    ("04_健康与寿命", "用眼健康与屏幕", "eye health screen time explained", False),
    ("05_生活质量", "精力管理不只时间管理", "energy management vs time management", False),
    ("05_生活质量", "断舍离入门", "decluttering minimalism how to start", False),
    ("05_生活质量", "单任务优于多任务", "single tasking vs multitasking explained", False),
    ("05_生活质量", "爱好为何重要", "why hobbies matter mental health", False),
    ("06_哲学与逻辑", "确认偏误", "confirmation bias explained psychology", False),
    ("06_哲学与逻辑", "稻草人谬误", "straw man fallacy explained", False),
    ("06_哲学与逻辑", "滑坡谬误", "slippery slope fallacy explained", False),
    ("06_哲学与逻辑", "诉诸权威与人身攻击", "ad hominem appeal to authority fallacy", False),
    ("07_心理学入门", "习得性无助", "learned helplessness seligman explained", False),
    ("07_心理学入门", "锚定效应", "anchoring bias psychology explained", False),
    ("08_决策与统计", "均值回归现象", "regression to the mean explained", False),
    ("08_决策与统计", "大数定律直觉", "law of large numbers intuition explained", False),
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
        for p in root.rglob("*.mp4"):
            for m in re.findall(r"_([A-Za-z0-9_-]{11})$", p.stem):
                ids.add(m)
    return ids


def search_pick(query, skip):
    cmd = ytdlp() + ["--flat-playlist", "--dump-json", "--playlist-end", "6",
                      "ytsearch6:%s" % query]
    r = run(cmd, timeout=140)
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
        if dur < 150 or dur > 1200:
            continue
        cand = {"id": vid, "title": j.get("title") or query, "duration": dur,
                "url": "https://www.youtube.com/watch?v=%s" % vid}
        if best is None or cand["duration"] < best["duration"]:
            best = cand
    return best


def safe(s):
    for ch in '\\/:*?"<>|':
        s = s.replace(ch, "_")
    return s.strip()[:30]


def download(url, outtmpl):
    fmt = "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=720]/best"
    cmd = ytdlp() + ["-f", fmt, "--merge-output-format", "mp4",
                      "--retries", "4", "--fragment-retries", "4",
                      "--newline", "--no-playlist", "--ffmpeg-location", FFMPEG,
                      "-o", outtmpl, url]
    r = run(cmd)
    return r.returncode


def merge(folder, stem):
    final = folder / (stem + ".mp4")
    if final.exists() and final.stat().st_size > 200000:
        return final
    vids = list(folder.glob(stem + ".f*.mp4"))
    auds = list(folder.glob(stem + ".f*.m4a")) + list(folder.glob(stem + ".m4a"))
    if vids and auds:
        subprocess.run([FFMPEG, "-y", "-i", str(vids[0]), "-i", str(auds[0]),
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                        "-movflags", "+faststart", str(final)],
                       capture_output=True, timeout=300)
    return final if final.exists() else None


def main():
    skip = existing_ids()
    log("deep expand skip=%d" % len(skip))
    idx = 200
    for category, cname, query, _ in ITEMS:
        log("=== %s" % cname)
        try:
            pick = search_pick(query, skip)
        except Exception as e:
            log(" fail %s" % e)
            continue
        if not pick:
            log(" no pick")
            continue
        skip.add(pick["id"])
        folder = OUT / category
        folder.mkdir(parents=True, exist_ok=True)
        stem = "%03d_%s_%s" % (idx, safe(cname), pick["id"])
        outtmpl = str(folder / (stem + ".%(ext)s"))
        log("  %ss %s" % (pick.get("duration"), pick["title"][:55]))
        rc = download(pick["url"], outtmpl)
        log("  rc=%s" % rc)
        if rc == 0:
            final = merge(folder, stem)
            if final:
                log("  ok %.1fMB" % (final.stat().st_size / 1e6))
                run(ytdlp() + ["--skip-download", "--write-subs", "--write-auto-subs",
                               "--sub-langs", "en,zh-Hans,zh", "--no-playlist",
                               "-o", outtmpl, pick["url"]], timeout=150)
        idx += 1
        time.sleep(1)
    log("deep expand done")


if __name__ == "__main__":
    main()
