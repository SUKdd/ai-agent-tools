# -*- coding: utf-8 -*-
"""认知扩容包2：吃掉剩余流量"""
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
LOG = OUT / "扩容包2日志.txt"

ITEMS = [
    # 哲学系列续
    ("06_哲学与逻辑", "知识论与怀疑论", "epistemology skepticism crash course philosophy", False),
    ("06_哲学与逻辑", "自由意志是否存在", "free will philosophy explained", False),
    ("06_哲学与逻辑", "功利主义与义务论", "utilitarianism deontology ethics compared", False),
    ("06_哲学与逻辑", "维特根斯坦与语言", "wittgenstein language philosophy intro", False),
    ("06_哲学与逻辑", "东方哲学概览", "eastern philosophy intro explained", False),
    # 心理学
    ("07_心理学入门", "记忆如何工作", "how memory works psychology explained", False),
    ("07_心理学入门", "动机与奖励系统", "motivation dopamine reward system psychology", False),
    ("07_心理学入门", "人格与自我概念", "personality self concept psychology intro", False),
    ("07_心理学入门", "社会心理学从众", "conformity asch social psychology explained", False),
    ("07_心理学入门", "偏见与刻板印象", "prejudice stereotyping psychology explained", False),
    # 决策与统计
    ("08_决策与统计", "贝叶斯思维生活应用", "bayesian thinking everyday life explained", False),
    ("08_决策与统计", "相关不等于因果", "correlation vs causation explained", False),
    ("08_决策与统计", "幸存者偏差", "survivorship bias explained", False),
    ("08_决策与统计", "期望值与风险决策", "expected value decision making risk", False),
    ("08_决策与统计", "基础统计学概念", "statistics basics explained beginners", False),
    # 财商续
    ("01_财商与理财", "信用与债务管理", "credit debt management explained", False),
    ("01_财商与理财", "年轻人报税基础", "taxes for young adults basics explained", False),
    ("01_财商与理财", "储蓄率与财务自由", "savings rate financial independence explained", False),
    ("01_财商与理财", "通胀如何吃掉钱", "inflation explained purchasing power", False),
    # 沟通与表达
    ("03_情商与沟通", "如何做清晰演讲", "how to give clear presentation public speaking", False),
    ("03_情商与沟通", "讲故事的力量", "storytelling power communication explained", False),
    ("03_情商与沟通", "谈判基础原则", "negotiation basics principled explained", False),
    # 健康续
    ("04_健康与寿命", "Zone2有氧训练", "zone 2 training explained longevity", False),
    ("04_健康与寿命", "蛋白质与肌肉老化", "protein muscle aging sarcopenia explained", False),
    ("04_健康与寿命", "心理健康基础", "mental health basics explained", False),
    ("04_健康与寿命", "正念与冥想科学", "mindfulness meditation science explained", False),
    # 工程思维/人生
    ("09_工程与人生", "第二曲线与职业", "career second curve reinvention explained", False),
    ("09_工程与人生", "如何避免专业偏见", "thinking outside your discipline explained", False),
    ("09_工程与人生", "长期主义生活", "long term thinking life explained", False),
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
        if dur and (dur < 180 or dur > max_dur):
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
    log("expand2 skip=%d" % len(skip))
    idx = 100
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
        log("  %s | %s" % (pick["id"], pick["title"][:68]))
        rc, err = download(pick["url"], outtmpl)
        log("  rc=%s" % rc)
        if rc != 0:
            for t in (err or "").splitlines()[-2:]:
                log("  " + t[:150])
            idx += 1
            continue
        final = merge(folder, stem)
        if final:
            log("  ok %.1fMB" % (final.stat().st_size / 1e6))
            run(ytdlp() + ["--skip-download", "--write-subs", "--write-auto-subs",
                           "--sub-langs", "en,zh-Hans,zh", "--no-playlist",
                           "-o", outtmpl, pick["url"]], timeout=200)
        idx += 1
        time.sleep(1.5)
    log("expand2 done")


if __name__ == "__main__":
    main()
