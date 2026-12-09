# -*- coding: utf-8 -*-
"""
电子信息大三 · YouTube 精选补充下载
目标盘: E:\
排除 H 盘已下载视频 ID
走 Clash 代理 127.0.0.1:7897
"""
import json
import os
import subprocess
import time
from pathlib import Path

YTDLP = r"D:\Download\小牛视频翻译GPU版本CUDA129\tools\py\Scripts\yt-dlp.exe"
FFMPEG = r"C:\Users\SKDD.I5-14600KF-SKDD\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe"
PROXY = "http://127.0.0.1:7897"
OUT = Path(r"E:\YouTube精选_电子信息_补充_20260917")
LOG = OUT / "下载日志.txt"
REPORT = OUT / "下载验收.json"

# H 盘已有（避免重复）
EXISTING = {
    "spUNpyF58BY", "r6sGWTCMz2k", "KuXjwB4LzSA", "j0wJBEZdwLs", "h7apO7q16V0",
    "oI_X2cMHNe0", "sTu3LwpF6XI", "fCbAafKLqC8", "LnzuMJLZRdU", "_Pqfjer8-O4",
    "dX9CGRZwD-w", "1I1vxu5qIUM", "_ZKNOKHpqE4", "UR0hOmjaHp0", "Mbx5IMICS_Y",
    "GK2pZ_oVU1o", "aircAruvnKk", "MBnnXbOM5S4",
    "fVO7LOhfn0w", "l58uYZi-xjk", "wKZYnHKyx7I", "kYhaqsCxltE", "k0zeegbCa38",
    "5BqqNbjDDTQ", "e4SKXvU4SGE", "RgnVjbq5nxg", "R-ciofN3rT8",
}

# 精选补充：覆盖大三常用方向，尽量与 H 盘不重叠
# (分类, 中文名, 搜索词或 URL, 期望数量)
CURATED = [
    ("01_概率与随机信号", "概率与贝叶斯直观理解", "3blue1brown bayes theorem visual", 1),
    ("01_概率与随机信号", "随机信号与噪声入门", "random signals noise communication systems lecture", 1),
    ("02_电磁场与微波", "电磁场可视化入门", "electromagnetic fields visualization intro", 1),
    ("02_电磁场与微波", "天线如何工作", "how antennas work explained", 1),
    ("03_模拟电路进阶", "运放为什么这样工作", "op amp how it works clearly", 1),
    ("03_模拟电路进阶", "反馈与稳定性直观", "negative feedback control intuition electronics", 1),
    ("04_数字信号处理", "数字滤波器 FIR IIR", "FIR IIR digital filter intuition", 1),
    ("04_数字信号处理", "采样与混叠", "sampling aliasing nyquist explained", 1),
    ("05_通信原理", "调制解调直观 QAM PSK", "digital modulation PSK QAM explained", 1),
    ("05_通信原理", "香农极限与信息论", "shannon limit information theory explained", 1),
    ("06_嵌入式与计算机", "单片机与寄存器入门", "microcontroller registers beginner embedded", 1),
    ("06_嵌入式与计算机", "总线与存储层次", "computer memory hierarchy cache explained", 1),
    ("07_工程实践", "示波器怎么用", "how to use oscilloscope beginner", 1),
    ("07_工程实践", "PCB 设计流程", "PCB design process beginner", 1),
    ("07_工程实践", "焊接与调试习惯", "electronics soldering debugging tips beginner", 1),
    ("08_半导体与器件", "二极管与能带", "semiconductor diode band diagram explained", 1),
    ("08_半导体与器件", "MOSFET 开关原理", "MOSFET as switch how it works", 1),
    ("09_学术与职业", "如何读工程论文", "how to read research papers engineering", 1),
    ("09_学术与职业", "电子信息就业方向", "electronics engineering career paths", 1),
]


def log(msg):
    line = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
    print(line, flush=True)
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def run(cmd, timeout=900):
    env = os.environ.copy()
    env["HTTP_PROXY"] = PROXY
    env["HTTPS_PROXY"] = PROXY
    env["ALL_PROXY"] = PROXY
    return subprocess.run(
        cmd,
        capture_output=True,
        timeout=timeout,
        env=env,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def search_top(query, n=8):
    cmd = [
        YTDLP,
        "--proxy", PROXY,
        "--flat-playlist",
        "--dump-json",
        "--playlist-end", str(n),
        f"ytsearch{n}:{query}",
    ]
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
        if not vid or vid in EXISTING:
            continue
        title = j.get("title") or query
        items.append({
            "id": vid,
            "title": title,
            "url": f"https://www.youtube.com/watch?v={vid}",
            "duration": j.get("duration"),
        })
    return items


def download_one(url, category, cname, index, meta_title):
    safe = "".join(c if c.isalnum() or c in "一二三四五六七八九十_-" or ("一" <= c <= "鿿") else "_" for c in cname)
    # keep chinese
    safe = cname
    for ch in '\\/:*?"<>|':
        safe = safe.replace(ch, "_")
    filename = f"{index:02d}_{safe}_%(id)s.%(ext)s"
    folder = OUT / category
    folder.mkdir(parents=True, exist_ok=True)
    outtmpl = str(folder / filename)

    cmd = [
        YTDLP,
        "--proxy", PROXY,
        "-f", "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=1080]+bestaudio/best[height<=1080]",
        "--merge-output-format", "mp4",
        "--write-subs",
        "--write-auto-subs",
        "--sub-langs", "en.*,zh-Hans,zh-CN,zh,zh-TW",
        "--sub-format", "srt/best",
        "--embed-subs",
        "--embed-metadata",
        "--retries", "5",
        "--fragment-retries", "5",
        "--newline",
        "-o", outtmpl,
        "--ffmpeg-location", FFMPEG,
        "--no-playlist",
        url,
    ]
    log(f"下载: {cname} | {url}")
    r = run(cmd, timeout=1800)
    rc = r.returncode
    log(f"  rc={rc}")
    if r.stderr:
        err = r.stderr.strip().splitlines()[-3:]
        for e in err:
            log(f"  err: {e[:200]}")
    files = list(folder.glob(f"*{index:02d}_{safe}*"))
    # also match by id
    files += list(folder.glob(f"*{meta_title and ''}*"))
    return rc, files


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    log(f"输出目录: {OUT}")
    log(f"排除 H 盘 ID 数量: {len(EXISTING)}")

    results = []
    idx = 0
    seen = set(EXISTING)

    for category, cname, query, take in CURATED:
        folder_name = category
        log(f"=== 分类 {folder_name} | {cname} | query={query}")
        try:
            candidates = search_top(query, n=8)
        except Exception as e:
            log(f"搜索失败: {e}")
            candidates = []
        if not candidates:
            # fallback: try URL-like query as-is
            log("无候选，跳过")
            results.append({"category": category, "name": cname, "status": "search_empty"})
            continue

        picked = None
        for c in candidates:
            if c["id"] in seen:
                continue
            # skip very long lectures (>35min) if possible
            dur = c.get("duration") or 0
            if dur and dur > 2400:
                continue
            picked = c
            break
        if not picked:
            picked = candidates[0]
            if picked["id"] in seen:
                log("候选均重复，跳过")
                results.append({"category": category, "name": cname, "status": "duplicate_only"})
                continue

        seen.add(picked["id"])
        idx += 1
        try:
            rc, files = download_one(picked["url"], category, cname, idx, picked["title"])
        except Exception as e:
            log(f"下载异常: {e}")
            rc, files = -1, []
        results.append({
            "category": category,
            "name": cname,
            "query": query,
            "video_id": picked["id"],
            "title": picked["title"],
            "url": picked["url"],
            "returncode": rc,
            "files": [str(p) for p in files],
            "status": "ok" if rc == 0 else "fail",
        })

    REPORT.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    log(f"完成。报告: {REPORT}")
    ok = sum(1 for r in results if r.get("status") == "ok")
    log(f"成功 {ok}/{len(results)}")


if __name__ == "__main__":
    main()
