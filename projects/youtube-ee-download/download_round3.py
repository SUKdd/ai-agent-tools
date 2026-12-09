# -*- coding: utf-8 -*-
"""第三轮扩充：更多自然/荒野 + 专业课补缺。cookies + 代理，约用 20-35GB。"""
import json
import os
import subprocess
import time
from pathlib import Path

YTDLP = r"D:\Download\小牛视频翻译GPU版本CUDA129\tools\py\Scripts\yt-dlp.exe"
FFMPEG = r"D:\Download\小牛视频翻译GPU版本CUDA129\tools\yt-dlp\ffmpeg.exe"
PROXY = "http://127.0.0.1:7897"
COOKIES = r"C:\Users\SKDD\youtube_cookies.txt"
OUT_N = Path(r"E:\YouTube精选_自然与荒野_20260917")
OUT_E = Path(r"E:\YouTube精选_电子信息_进阶_20260917")
LOG = OUT_N / "第三轮下载日志.txt"

# 已下载 ID（粗略：从文件名抽 11 位）
EXISTING = set()


def scan_existing():
    ids = set()
    for root in (OUT_N, OUT_E):
        if not root.exists():
            continue
        for p in root.rglob("*.mp4"):
            name = p.stem
            # last token often the video id
            parts = name.replace("_", " ").split()
            for part in [name[-11:], parts[-1] if parts else ""]:
                part = part.strip()
                if len(part) == 11 and part.replace("-", "").replace("_", "").isalnum():
                    ids.add(part)
            # pattern _XXXXXXXXXXX at end before .mp4
            import re
            for m in re.findall(r"_([A-Za-z0-9_-]{11})$", p.stem):
                ids.add(m)
    return ids


NATURE = [
    ("01_自然纪录片", "星空银河 4K", "milky way night sky 4k nature short", True),
    ("01_自然纪录片", "火山与地热 4K", "volcano geothermal 4k nature short", True),
    ("01_自然纪录片", "沙漠日落 4K", "desert sunset 4k nature scenic short", True),
    ("02_荒野求生", "丛林求生技巧", "jungle survival skills short bushcraft", False),
    ("02_荒野求生", "雪地求生", "winter snow survival bushcraft short", False),
    ("02_荒野求生", "荒野钓鱼取食", "wilderness fishing catch cook survival", False),
    ("02_荒野求生", "绳结与工具", "bushcraft knots tools wilderness short", False),
    ("03_自然旅行", "挪威峡湾 4K", "norway fjords 4k nature travel short", True),
    ("03_自然旅行", "加拿大落基山 4K", "canadian rockies 4k mountains short", True),
    ("03_自然旅行", "瑞士湖光山色 4K", "switzerland lakes mountains 4k short", True),
    ("03_自然旅行", "苏格兰高地 4K", "scotland highlands 4k nature short", True),
    ("04_露营与户外", "湖边独木舟露营 4K", "lake canoe camping 4k outdoor short", True),
    ("04_露营与户外", "雨林露营夜声", "rainforest camping night sounds short", False),
    ("04_露营与户外", "沙漠星空露营", "desert camping night stars outdoor", False),
    ("05_观鸟与动物", "猫头鹰与猛禽 4K", "owl birds of prey 4k wildlife short", True),
    ("05_观鸟与动物", "海洋哺乳动物 4K", "whales dolphins 4k ocean wildlife short", True),
    ("05_观鸟与动物", "棕熊捕鱼", "brown bear fishing salmon wildlife short", False),
    ("05_观鸟与动物", "雪豹与高山动物", "snow leopard mountain wildlife short", False),
]

EE = [
    ("01_控制理论进阶", "奈奎斯特图稳定判据", "nyquist plot stability criterion explained", False),
    ("03_通信系统", "QPSK_16QAM星座图", "QPSK 16QAM constellation diagram explained", False),
    ("04_数字逻辑与体系结构", "RISC_V指令集简介", "RISC V instruction set architecture intro", False),
    ("05_信号完整性与PCB", "串扰与端接", "crosstalk termination PCB signal integrity", False),
    ("06_电源与功率电子", "LLC谐振变换器", "LLC resonant converter explained", False),
    ("07_嵌入式进阶", "DMA与中断优先级", "DMA interrupt priority embedded explained", False),
    ("08_机器学习与电子", "卷积神经网络可视化", "convolutional neural network visualized explained", False),
    ("09_仪器与实验", "逻辑分析仪入门", "logic analyzer beginner tutorial", False),
    ("11_经典科普升级", "光刻机原理动画", "lithography how chips are made animated", False),
    ("11_经典科普升级", "雷达如何工作", "how radar works explained", False),
    ("02_电磁场进阶", "波导与谐振腔", "waveguide resonant cavity explained", False),
    ("10_数学与算法", "傅里叶级数进阶应用", "fourier series applications engineering", False),
]


def log(m):
    line = "[%s] %s" % (time.strftime("%H:%M:%S"), m)
    print(line, flush=True)
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def run(cmd, timeout=7200):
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


def search_one(query, max_dur=2000, prefer_4k=False):
    cmd = ytdlp() + ["--flat-playlist", "--dump-json", "--playlist-end", "10",
                      "ytsearch10:%s" % query]
    r = run(cmd, timeout=180)
    items = []
    for line in (r.stdout or "").splitlines():
        if not line.startswith("{"):
            continue
        try:
            j = json.loads(line)
        except Exception:
            continue
        vid = j.get("id")
        if not vid or vid in EXISTING:
            continue
        dur = j.get("duration") or 0
        title = j.get("title") or ""
        tl = title.lower()
        if "full episode" in tl or "full movie" in tl:
            continue
        if dur and (dur < 180 or dur > max_dur):
            continue
        items.append({
            "id": vid, "title": title, "duration": dur,
            "url": "https://www.youtube.com/watch?v=%s" % vid,
            "fourk": ("4k" in tl or "uhd" in tl or "2160" in title),
        })
    if not items:
        return None
    if prefer_4k:
        items.sort(key=lambda x: (not x["fourk"], -(x["duration"] or 0)))
    return items[0]


def safe(s):
    for ch in '\\/:*?"<>|':
        s = s.replace(ch, "_")
    return s.strip()[:36]


def dl(url, outtmpl, prefer_4k=True):
    if prefer_4k:
        fmt = ("bestvideo[height<=2160][ext=mp4]+bestaudio[ext=m4a]/"
               "bestvideo[height<=1440]+bestaudio/best[height<=1080]/best")
    else:
        fmt = "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080]/best"
    cmd = ytdlp() + ["-f", fmt, "--merge-output-format", "mp4",
                      "--retries", "5", "--fragment-retries", "5",
                      "--sleep-requests", "1.0",
                      "--newline", "--no-playlist", "--ffmpeg-location", FFMPEG,
                      "-o", outtmpl, url]
    r = run(cmd)
    return r.returncode, (r.stderr or "")


def subs(url, outtmpl):
    cmd = ytdlp() + ["--skip-download", "--write-subs", "--write-auto-subs",
                      "--sub-langs", "en,zh-Hans,zh-CN,zh",
                      "--sleep-requests", "2", "--retries", "3",
                      "--no-playlist", "-o", outtmpl, url]
    run(cmd, timeout=300)


def merge_parts(folder, stem):
    vids = list(folder.glob(stem + ".f*.mp4"))
    auds = list(folder.glob(stem + ".f*.m4a")) + list(folder.glob(stem + ".m4a"))
    final = folder / (stem + ".mp4")
    if final.exists() and final.stat().st_size > 400000:
        return final
    if vids and auds:
        try:
            subprocess.run([FFMPEG, "-y", "-i", str(vids[0]), "-i", str(auds[0]),
                            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                            "-movflags", "+faststart", str(final)],
                           capture_output=True, timeout=900)
        except Exception as e:
            log("  merge fail %s" % e)
    return final if final.exists() else None


def process_batch(items, out_root, prefer_4k_default, start_idx):
    idx = start_idx
    for category, cname, query, prefer_4k in items:
        log("=== %s | %s" % (category, cname))
        try:
            pick = search_one(query, prefer_4k=prefer_4k or prefer_4k_default)
        except Exception as e:
            log("  search fail %s" % e)
            continue
        if not pick:
            log("  no pick")
            continue
        EXISTING.add(pick["id"])
        folder = out_root / category
        folder.mkdir(parents=True, exist_ok=True)
        stem = "%02d_%s_%s" % (idx, safe(cname), pick["id"])
        outtmpl = str(folder / (stem + ".%(ext)s"))
        log("  pick %s | %s | %ss" % (pick["id"], pick["title"][:70], pick.get("duration")))
        rc, err = dl(pick["url"], outtmpl, prefer_4k=prefer_4k or prefer_4k_default)
        log("  rc=%s" % rc)
        if rc != 0:
            for t in (err or "").splitlines()[-3:]:
                log("  " + t[:180])
            rc, err = dl(pick["url"], outtmpl, prefer_4k=False)
            log("  retry1080 rc=%s" % rc)
            if rc != 0:
                idx += 1
                continue
        final = merge_parts(folder, stem)
        if final:
            log("  ok %s %.1fMB" % (final.name, final.stat().st_size / 1e6))
            try:
                subs(pick["url"], outtmpl)
            except Exception:
                pass
        idx += 1
        time.sleep(3)
    return idx


def main():
    global EXISTING
    EXISTING = scan_existing()
    log("existing ids=%d" % len(EXISTING))
    i = process_batch(NATURE, OUT_N, True, 30)
    process_batch(EE, OUT_E, False, i)
    log("round3 done")


if __name__ == "__main__":
    main()
