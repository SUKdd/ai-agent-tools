# -*- coding: utf-8 -*-
"""
考点补缺·第二轮（2026-09-30 晚）：对照 15 号大题手册 45 个必考题型找出的视频缺漏
输出: E:\YouTube精选_考点补缺第二轮_20260930
复用 download_exam_topics.py 管线（yt-dlp / ffmpeg / Clash 7897），去重扫描 E/H 两盘已有视频 ID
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
OUT = Path(r"E:\YouTube精选_考点补缺第二轮_20260930")
LOG = OUT / "下载日志.txt"
REPORT = OUT / "下载验收.json"
ID_RE = re.compile(r"_([A-Za-z0-9_-]{11})\.mp4$", re.IGNORECASE)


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
    for extra in [Path("H:/YouTube精选_电子信息_20260917"), Path("H:/梅森公式_YouTube精选")]:
        if extra.exists():
            roots.append(extra)
    for root in roots:
        for p in root.rglob("*.mp4"):
            m = ID_RE.search(p.name)
            if m:
                seen.add(m.group(1))
    log(f"磁盘扫描去重: 已有视频 ID {len(seen)} 个")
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
        items.append({"id": vid, "title": j.get("title") or query,
                      "url": f"https://www.youtube.com/watch?v={vid}",
                      "duration": j.get("duration")})
    return items


def download_one(url, category, cname, index):
    folder = OUT / category
    folder.mkdir(parents=True, exist_ok=True)
    outtmpl = str(folder / f"{index:02d}_{cname}_%(id)s.%(ext)s")
    base = [
        YTDLP, "--proxy", PROXY,
        "-f", "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=1080]+bestaudio/best[height<=1080]",
        "--merge-output-format", "mp4",
        "--concurrent-fragments", "1",   # 串行写 .part，避免并行碎片触发批量删除拦截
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


# (分类, 中文名, 搜索词) —— 按考试紧急度排序：概率论最先考
CURATED = [
    ("01_概率论_二维分布与数字特征", "二维随机变量边缘条件分布", "joint marginal conditional distribution two random variables example"),
    ("01_概率论_二维分布与数字特征", "期望方差协方差计算", "expectation variance covariance calculation examples probability"),
    ("01_概率论_二维分布与数字特征", "随机变量函数的分布", "distribution of function of random variable CDF technique example"),
    ("02_电磁场_求场与垂直入射", "高斯定理求对称场", "Gauss law electric field calculation symmetry examples"),
    ("02_电磁场_求场与垂直入射", "安培环路定理求磁场", "Ampere circuital law magnetic field examples solenoid toroid"),
    ("02_电磁场_求场与垂直入射", "垂直入射反射系数驻波比", "plane wave normal incidence reflection coefficient standing wave ratio"),
    ("03_通信原理_速率与PCM编码", "码元速率与信息速率", "baud rate vs bit rate explained digital communication"),
    ("03_通信原理_速率与PCM编码", "A律13折线PCM编码", "A-law 13 segment PCM encoding example"),
    ("03_通信原理_速率与PCM编码", "眼图与码间干扰", "eye diagram intersymbol interference explained"),
    ("04_DSP_逆变换与滤波器设计", "逆z变换部分分式法", "inverse z transform partial fraction expansion examples"),
    ("04_DSP_逆变换与滤波器设计", "差分方程求系统函数与h(n)", "difference equation transfer function causality stability impulse response"),
    ("04_DSP_逆变换与滤波器设计", "循环卷积与线性卷积", "circular convolution vs linear convolution DFT example"),
    ("04_DSP_逆变换与滤波器设计", "双线性变换设计IIR", "bilinear transform IIR Butterworth filter design example"),
    ("04_DSP_逆变换与滤波器设计", "窗函数法设计FIR", "FIR filter design window method example hamming"),
    ("05_控制工程_稳态误差", "稳态误差与误差系数", "steady state error Kp Kv Ka control systems example"),
    ("06_检测技术_静态特性与电容压电", "传感器静态特性指标", "sensor static characteristics linearity sensitivity hysteresis explained"),
    ("06_检测技术_静态特性与电容压电", "电容式传感器与差动", "capacitive sensor differential displacement measurement explained"),
    ("06_检测技术_静态特性与电容压电", "压电传感器与电荷放大器", "piezoelectric sensor charge amplifier explained"),
    ("07_弱信号_ENBW与平均降噪", "等效噪声带宽ENBW", "equivalent noise bandwidth ENBW explained"),
    ("07_弱信号_ENBW与平均降噪", "信号平均与Boxcar降噪", "signal averaging noise reduction boxcar integrator explained"),
    ("07_弱信号_ENBW与平均降噪", "噪声系数级联Friis公式", "noise figure cascade Friis formula explained"),
    ("08_数字化测量_误差理论", "引用误差与准确度等级", "instrument accuracy class full scale percentage error explained"),
    ("08_数字化测量_误差理论", "贝塞尔公式与测量不确定度", "Bessel formula standard deviation measurement uncertainty example"),
    ("09_数字系统_卡诺图与时序分析", "卡诺图化简", "Karnaugh map minimization examples digital logic"),
    ("09_数字系统_卡诺图与时序分析", "时序电路状态分析", "sequential circuit analysis state table state diagram example"),
    ("10_Linux_vim与编辑", "vim基础操作", "vim tutorial basics editing commands"),
]

MAX_DUR = 2400


def already_done(category, cname):
    """该分类目录下已有此考点的合成 mp4（非 .f 中间件）则跳过"""
    folder = OUT / category
    if not folder.exists():
        return False
    for p in folder.glob(f"*_{cname}_*.mp4"):
        if not re.search(r"\.f\d+", p.name) and not p.name.endswith(".part"):
            return True
    return False


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    log("=== 考点补缺第二轮下载开始 ===")
    seen = collect_existing_ids()
    results = []
    ok = 0
    cat_idx = {}
    for category, cname, query in CURATED:
        cat_idx[category] = cat_idx.get(category, 0) + 1
        if already_done(category, cname):
            log(f"=== {category} | {cname} | 已有成品，跳过")
            results.append({"cat": category, "name": cname, "status": "skipped_exists"})
            ok += 1
            continue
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
        seen.add(picked["id"])
        try:
            rc = download_one(picked["url"], category, cname, cat_idx[category])
        except subprocess.TimeoutExpired:
            log("  下载超时")
            rc = -1
        results.append({"cat": category, "name": cname, "id": picked["id"],
                        "title": picked["title"][:80], "rc": rc})
        if rc == 0:
            ok += 1
        time.sleep(10)
    try:
        with open(REPORT, "w", encoding="utf-8") as f:
            json.dump({"total": len(CURATED), "ok": ok, "items": results},
                      f, ensure_ascii=False, indent=2)
    except Exception as e:
        log(f"报告写入失败: {e}")
    log(f"=== 完成: 成功 {ok}/{len(CURATED)}，报告 {REPORT}")


if __name__ == "__main__":
    main()
