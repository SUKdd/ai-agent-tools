# -*- coding: utf-8 -*-
"""认知提升包：财商、思维、情商、健康长寿、生活质量。约用 12-18GB。"""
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
LOG = OUT / "下载日志.txt"

ITEMS = [
    # 财商
    ("01_财商与理财", "复利为何强大", "compound interest explained simply", False),
    ("01_财商与理财", "指数基金入门", "index funds investing for beginners explained", False),
    ("01_财商与理财", "个人预算与现金流", "personal budget cash flow management explained", False),
    ("01_财商与理财", "风险与分散投资", "risk diversification investing explained", False),
    ("01_财商与理财", "时间价值与贴现", "time value of money discounting explained", False),
    ("01_财商与理财", "行为经济学偏差", "behavioral economics cognitive biases money", False),
    # 智商 / 思维 / 学习
    ("02_思维与学习", "如何高效学习", "how to learn effectively science based", False),
    ("02_思维与学习", "批判性思维入门", "critical thinking beginner explained", False),
    ("02_思维与学习", "费曼学习法", "feynman technique learning explained", False),
    ("02_思维与学习", "系统一系统二思考", "kahneman system 1 system 2 thinking explained", False),
    ("02_思维与学习", "认知偏差清单", "cognitive biases explained overview", False),
    ("02_思维与学习", "如何阅读学术论文", "how to read research papers efficiently", False),
    # 情商 / 沟通
    ("03_情商与沟通", "情绪智力是什么", "emotional intelligence eq explained", False),
    ("03_情商与沟通", "积极倾听技巧", "active listening skills communication", False),
    ("03_情商与沟通", "非暴力沟通要点", "nonviolent communication nvc explained", False),
    ("03_情商与沟通", "如何处理冲突", "how to handle conflict constructively", False),
    ("03_情商与沟通", "同理心训练", "empathy how to develop explained", False),
    # 健康 / 寿命
    ("04_健康与寿命", "睡眠为何重要", "why sleep is important science explained", False),
    ("04_健康与寿命", "长寿研究要点", "longevity science what actually works", False),
    ("04_健康与寿命", "有氧与力量训练", "cardio vs strength training health benefits", False),
    ("04_健康与寿命", "饮食与代谢健康", "nutrition metabolic health explained", False),
    ("04_健康与寿命", "压力与恢复", "stress recovery cortisol health explained", False),
    ("04_健康与寿命", "习惯与健康行为", "habit formation health behavior science", False),
    # 生活质量
    ("05_生活质量", "深度工作与专注", "deep work focus cal newport explained", False),
    ("05_生活质量", "极简与优先级", "minimalism priorities quality of life", False),
    ("05_生活质量", "时间管理原则", "time management principles effective", False),
    ("05_生活质量", "心流状态如何进入", "flow state how to enter explained", False),
    ("05_生活质量", "意义感与目标", "meaning purpose goals psychology explained", False),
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
        tl = title.lower()
        if any(x in tl for x in ("full lecture", "full episode", "course part 1")):
            # long lectures ok if <40min
            if dur and dur > 2400:
                continue
        if dur and (dur < 200 or dur > max_dur):
            continue
        # prefer educational channels-ish titles
        cands.append({"id": vid, "title": title, "duration": dur,
                      "url": "https://www.youtube.com/watch?v=%s" % vid})
    return cands[0] if cands else None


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
        try:
            subprocess.run([FFMPEG, "-y", "-i", str(vids[0]), "-i", str(auds[0]),
                            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                            "-movflags", "+faststart", str(final)],
                           capture_output=True, timeout=600)
        except Exception as e:
            log(" merge %s" % e)
    return final if final.exists() else None


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    skip = existing_ids()
    log("cognition pack start skip=%d" % len(skip))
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
        log("  %s | %s | %ss" % (pick["id"], pick["title"][:65], pick.get("duration")))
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
            cmd = ytdlp() + ["--skip-download", "--write-subs", "--write-auto-subs",
                              "--sub-langs", "en,zh-Hans,zh", "--no-playlist",
                              "-o", outtmpl, pick["url"]]
            run(cmd, timeout=240)
        idx += 1
        time.sleep(2)
    log("cognition pack done")


if __name__ == "__main__":
    main()
