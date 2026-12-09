# -*- coding: utf-8 -*-
"""按用户指定主题再拓展：财商/智商学习/情商/生活质量/寿命健康/哲学 — 1080p 短片优先"""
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
LOG = OUT / "主题拓展日志.txt"

ITEMS = [
    # 财商
    ("01_财商与理财", "资产与负债区别", "assets vs liabilities rich dad explained", False),
    ("01_财商与理财", "复利计算实战例", "compound interest examples calculation", False),
    ("01_财商与理财", "基金费率如何影响收益", "expense ratio fees investing impact", False),
    ("01_财商与理财", "应急基金该存多少", "emergency fund how much explained", False),
    ("01_财商与理财", "沉没成本谬误与钱", "sunk cost fallacy money decisions", False),
    ("01_财商与理财", "购买力与真实回报", "real return purchasing power investing", False),
    # 智商/学习
    ("02_思维与学习", "间隔重复记忆法", "spaced repetition learning explained", False),
    ("02_思维与学习", "主动回忆比划重点有效", "active recall vs highlighting studying", False),
    ("02_思维与学习", "刻意练习四要素", "deliberate practice ericsson explained", False),
    ("02_思维与学习", "成长型思维", "growth mindset dweck explained", False),
    ("02_思维与学习", "如何做知识体系笔记", "zettelkasten note taking knowledge system", False),
    ("02_思维与学习", "注意力分散如何训练专注", "attention focus training how to explained", False),
    ("02_思维与学习", "类比与第一性原理", "first principles thinking analogy explained", False),
    # 情商
    ("03_情商与沟通", "自我觉察是什么", "self awareness emotional intelligence explained", False),
    ("03_情商与沟通", "情绪调节策略", "emotion regulation strategies psychology", False),
    ("03_情商与沟通", "边界感与拒绝", "setting boundaries saying no psychology", False),
    ("03_情商与沟通", "赞美与反馈的技巧", "praise constructive feedback communication", False),
    ("03_情商与沟通", "亲密关系沟通模式", "attachment communication relationships psychology", False),
    # 生活质量
    ("05_生活质量", "决策疲劳与意志力", "decision fatigue willpower explained", False),
    ("05_生活质量", "数字极简与手机", "digital minimalism smartphone attention", False),
    ("05_生活质量", "晨间例程设计", "morning routine design productivity explained", False),
    ("05_生活质量", "环境设计促好习惯", "environment design habits james clear", False),
    ("05_生活质量", "休闲为何需要主动规划", "active leisure why plan free time", False),
    ("05_生活质量", "人际关系与长寿研究", "relationships longevity harvard study", False),
    # 寿命/健康
    ("04_健康与寿命", "步数与死亡率研究", "steps mortality walking research explained", False),
    ("04_健康与寿命", "久坐的危害", "sitting sedentary health risks explained", False),
    ("04_健康与寿命", "咖啡与健康证据", "coffee health benefits evidence explained", False),
    ("04_健康与寿命", "维生素D与户外", "vitamin D sunlight health explained", False),
    ("04_健康与寿命", "口腔健康与全身", "oral health systemic health connection", False),
    ("04_健康与寿命", "社会连接与健康", "social connection health loneliness explained", False),
    ("04_健康与寿命", "预防医学思维", "preventive medicine thinking health explained", False),
    # 哲学再拓展
    ("06_哲学与逻辑", "奥卡姆剃刀", "occams razor explained philosophy science", False),
    ("06_哲学与逻辑", "波普尔证伪主义", "popper falsification philosophy of science", False),
    ("06_哲学与逻辑", "无知之幕正义论", "rawls veil of ignorance justice explained", False),
    ("06_哲学与逻辑", "电车难题伦理", "trolley problem ethics explained", False),
    ("06_哲学与逻辑", "幸福悖论与享乐适应", "hedonic adaptation happiness paradox explained", False),
    ("06_哲学与逻辑", "虚无主义与意义重建", "nihilism meaning philosophy explained", False),
]


def log(m):
    line = "[%s] %s" % (time.strftime("%H:%M:%S"), m)
    print(line, flush=True)
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def run(cmd, timeout=3000):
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
    # 更短优先：额度有限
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
        if dur < 180 or dur > 1500:  # 3-25 min
            continue
        cand = {"id": vid, "title": j.get("title") or query, "duration": dur,
                "url": "https://www.youtube.com/watch?v=%s" % vid}
        if best is None or cand["duration"] < best["duration"]:
            best = cand
    return best


def safe(s):
    for ch in '\\/:*?"<>|':
        s = s.replace(ch, "_")
    return s.strip()[:32]


def download(url, outtmpl):
    fmt = "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=720]/best"
    cmd = ytdlp() + ["-f", fmt, "--merge-output-format", "mp4",
                      "--retries", "4", "--fragment-retries", "4",
                      "--newline", "--no-playlist", "--ffmpeg-location", FFMPEG,
                      "-o", outtmpl, url]
    r = run(cmd)
    return r.returncode, (r.stderr or "")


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
    skip = existing_ids()
    log("theme expand skip=%d" % len(skip))
    idx = 140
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
        log("  %s | %ss | %s" % (pick["id"], pick.get("duration"), pick["title"][:60]))
        rc, err = download(pick["url"], outtmpl)
        log("  rc=%s" % rc)
        if rc != 0:
            idx += 1
            continue
        final = merge(folder, stem)
        if final:
            log("  ok %.1fMB" % (final.stat().st_size / 1e6))
            run(ytdlp() + ["--skip-download", "--write-subs", "--write-auto-subs",
                           "--sub-langs", "en,zh-Hans,zh", "--no-playlist",
                           "-o", outtmpl, pick["url"]], timeout=180)
        idx += 1
        time.sleep(1.2)
    log("theme expand done")


if __name__ == "__main__":
    main()
