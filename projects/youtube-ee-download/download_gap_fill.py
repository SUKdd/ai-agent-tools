# -*- coding: utf-8 -*-
"""
考点补充·缺口补齐批次（2026-09-30 下午）
补齐对象：通信原理（原批次为 0）、Linux（原批次为 0）、电磁场镜像法/传输线、
弱信号热噪声、检测技术热电偶（原批次 rc=1 重试）。
复用 download_exam_topics.py 的管线（yt-dlp/ffmpeg/Clash 7897/磁盘扫描去重/同一日志）。
"""
import json
import os
import re
import subprocess
import time
from pathlib import Path

YTDLP = r"D:\Download\小牛视频翻译GPU版本CUDA129\tools\py\Scripts\yt-dlp.exe"
FFMPEG = r"D:\Download\小牛视频翻译GPU版本CUDA129\tools\yt-dlp\ffmpeg.exe"
PROXY = "http://127.0.0.1:7897"
OUT = Path(r"E:\YouTube精选_课程考点补充_20260930")
LOG = OUT / "下载日志.txt"
REPORT = OUT / "下载验收_补充.json"
ID_RE = re.compile(r"_([A-Za-z0-9_-]{11})\.mp4$", re.IGNORECASE)

# (类别, 中文名, 搜索词, 指定编号 None=自动续 25 起)
CURATED = [
    # --- 09 通信原理（此前零覆盖；对应复习文档 02 的考点） ---
    ("09_通信原理_调制与基带", "模拟调制AM_DSB_SSB", "AM DSB SSB modulation explained linear modulation", None),
    ("09_通信原理_调制与基带", "FM调制与卡森公式", "FM frequency modulation Carson rule bandwidth explained", None),
    ("09_通信原理_调制与基带", "PCM抽样量化编码", "pulse code modulation PCM sampling quantization encoding explained", None),
    ("09_通信原理_调制与基带", "奈奎斯特准则与滚降", "Nyquist criterion intersymbol interference raised cosine explained", None),
    ("09_通信原理_调制与基带", "二进制数字调制比较", "ASK FSK PSK digital modulation comparison bandwidth BER", None),
    ("09_通信原理_调制与基带", "匹配滤波器", "matched filter explained maximize SNR detection", None),
    # --- 10 Linux 操作系统（此前零覆盖；对应复习文档 09 的考点） ---
    ("10_Linux操作系统_权限与脚本", "Linux文件权限chmod", "Linux file permissions chmod explained", None),
    ("10_Linux操作系统_权限与脚本", "Shell脚本入门", "bash shell scripting tutorial for beginners", None),
    ("10_Linux操作系统_权限与脚本", "find与grep查找", "find and grep command Linux tutorial", None),
    ("10_Linux操作系统_权限与脚本", "Linux进程管理", "Linux process management ps top kill commands tutorial", None),
    # --- 07 电磁场补难点（镜像法/传输线驻波是期末大题） ---
    ("07_电磁场_麦氏方程与极化", "镜像法直观理解", "method of images electrostatics explained point charge grounded plane", None),
    ("07_电磁场_麦氏方程与极化", "传输线反射与驻波", "transmission line reflection coefficient standing wave VSWR explained", None),
    # --- 06 弱信号：热噪声计算是期中计算题 ---
    ("06_弱信号检测_锁定放大器", "热噪声与SNR计算", "Johnson Nyquist thermal noise resistor explained", None),
    # --- 05 检测技术：重试原批次失败项 ---
    ("05_检测技术_电桥与热电偶", "热电偶原理与冷端补偿", "thermocouple explained cold junction compensation", 19),
]

MAX_DUR = 2400


def log(msg):
    line = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
    print(line, flush=True)
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def collect_existing_ids():
    seen = set()
    roots = list(Path("E:/").glob("YouTube精选*"))
    h = Path("H:/YouTube精选_电子信息_20260917")
    if h.exists():
        roots.append(h)
    for root in roots:
        for p in root.rglob("*.mp4"):
            m = ID_RE.search(p.name)
            if m:
                seen.add(m.group(1))
    log(f"磁盘扫描去重: 发现已有视频 ID {len(seen)} 个")
    return seen


def run(cmd, timeout=900):
    env = os.environ.copy()
    env["HTTP_PROXY"] = PROXY
    env["HTTPS_PROXY"] = PROXY
    env["ALL_PROXY"] = PROXY
    return subprocess.run(cmd, capture_output=True, timeout=timeout,
                          env=env, text=True, encoding="utf-8", errors="replace")


def search_top(query, n=8, exclude=None):
    cmd = [YTDLP, "--proxy", PROXY, "--flat-playlist", "--dump-json",
           "--playlist-end", str(n), f"ytsearch{n}:{query}"]
    r = run(cmd, timeout=120)
    items = []
    for line in (r.stdout or "").splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            j = json.loads(line)
        except Exception:
            continue
        vid = j.get("id")
        if not vid or (exclude and vid in exclude):
            continue
        items.append({
            "id": vid,
            "title": j.get("title") or query,
            "url": f"https://www.youtube.com/watch?v={vid}",
            "duration": j.get("duration"),
        })
    return items


def download_one(url, category, cname, index):
    folder = OUT / category
    folder.mkdir(parents=True, exist_ok=True)
    outtmpl = str(folder / f"{index:02d}_{cname}_%(id)s.%(ext)s")
    base = [
        YTDLP, "--proxy", PROXY,
        "-f", "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=1080]+bestaudio/best[height<=1080]",
        "--merge-output-format", "mp4",
        "--sleep-requests", "3",
        "--retries", "5", "--fragment-retries", "5",
        "--newline", "-o", outtmpl,
        "--ffmpeg-location", FFMPEG, "--no-playlist", url,
    ]
    with_subs = base[:1] + ["--write-subs", "--write-auto-subs",
                            "--sub-langs", "en.*,zh-Hans,zh-CN,zh,zh-TW",
                            "--sub-format", "srt/best",
                            "--embed-subs", "--embed-metadata"] + base[1:]
    no_subs = base[:1] + ["--no-write-subs", "--embed-metadata"] + base[1:]
    log(f"下载: {category}/{cname} | {url}")
    r = run(with_subs, timeout=1800)
    rc = r.returncode
    if rc != 0:
        log("  字幕尝试失败，降级为无字幕重试")
        time.sleep(8)
        r = run(no_subs, timeout=1800)
        rc = r.returncode
    log(f"  rc={rc}")
    if r.stderr:
        for e in r.stderr.strip().splitlines()[-2:]:
            log(f"  err: {e[:180]}")
    return rc


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    log("=== 缺口补齐批次开始（通信原理/Linux/电磁场补充/热噪声/热电偶重试） ===")
    seen = collect_existing_ids()
    results = []
    auto_idx = 25  # 原批次 01-24 已用
    ok = 0
    for category, cname, query, fixed_idx in CURATED:
        log(f"=== {category} | {cname} | {query}")
        try:
            cands = search_top(query, n=8, exclude=seen)
        except Exception as e:
            log(f"搜索失败: {e}")
            results.append({"cat": category, "name": cname, "status": "search_error"})
            continue
        picked = None
        for c in cands:
            dur = c.get("duration") or 0
            if dur and dur > MAX_DUR:
                continue
            picked = c
            break
        if not picked and cands:
            picked = cands[0]
        if not picked:
            log("无候选，跳过")
            results.append({"cat": category, "name": cname, "status": "no_candidate"})
            continue
        idx = fixed_idx if fixed_idx is not None else auto_idx
        auto_idx += 1
        seen.add(picked["id"])
        # 重试项：先清掉可能的半截文件
        if fixed_idx is not None:
            for p in (OUT / category).glob(f"{fixed_idx:02d}_{cname}*"):
                p.unlink(missing_ok=True)
        try:
            rc = download_one(picked["url"], category, cname, idx)
        except subprocess.TimeoutExpired:
            log("  下载超时")
            rc = -1
        results.append({"cat": category, "name": cname, "id": picked["id"],
                        "title": picked["title"][:80], "rc": rc, "index": idx})
        if rc == 0:
            ok += 1
        time.sleep(10)
    try:
        with open(REPORT, "w", encoding="utf-8") as f:
            json.dump({"total": len(CURATED), "ok": ok, "items": results},
                      f, ensure_ascii=False, indent=2)
    except Exception as e:
        log(f"报告写入失败: {e}")
    log(f"=== 补齐完成: 成功 {ok}/{len(CURATED)}，报告 {REPORT}")


if __name__ == "__main__":
    main()
