# -*- coding: utf-8 -*-
"""
考点补充下载 · 按期末考试优先级（2026-09-30）
输出: E:\YouTube精选_课程考点补充_20260930
去重: 扫描 E:\YouTube精选* 与 H:\YouTube精选_电子信息_20260917 的已有视频 ID
复用 download_ee_youtube.py 的管线（yt-dlp/ffmpeg/Clash 7897）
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
    """扫描 E 盘全部 YouTube精选* 与 H 盘视频文件夹，提取已有视频 ID"""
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


# (优先级分组, 中文名, 搜索词) —— 按考试紧急度排序；PID/FFT/控制系统已有故不重复
CURATED = [
    ("01_概率论_参数估计与检验", "最大似然估计直观", "maximum likelihood estimation clearly explained"),
    ("01_概率论_参数估计与检验", "矩估计方法", "method of moments estimation example"),
    ("01_概率论_参数估计与检验", "置信区间直观理解", "confidence interval intuition explained"),
    ("01_概率论_参数估计与检验", "假设检验两类错误", "hypothesis testing type 1 type 2 errors explained"),
    ("01_概率论_参数估计与检验", "中心极限定理可视化", "central limit theorem visualization 3blue1brown"),
    ("02_控制工程_Routh与二阶系统", "劳斯判据例题", "Routh Hurwitz stability criterion example"),
    ("02_控制工程_Routh与二阶系统", "二阶系统超调与阻尼", "second order system damping ratio overshoot step response"),
    ("02_控制工程_Routh与二阶系统", "根轨迹基础", "root locus method basics control"),
    ("02_控制工程_Routh与二阶系统", "Bode图手绘", "how to draw Bode plot by hand"),
    ("02_控制工程_Routh与二阶系统", "PID参数整定", "PID tuning explained Ziegler Nichols"),
    ("03_数字系统设计_Verilog与状态机", "Verilog入门", "Verilog HDL tutorial beginners fpga"),
    ("03_数字系统设计_Verilog与状态机", "状态机三段式", "finite state machine Verilog FPGA design"),
    ("03_数字系统设计_Verilog与状态机", "计数器74161任意进制", "74161 counter configurable modulus digital electronics"),
    ("03_数字系统设计_Verilog与状态机", "亚稳态与跨时钟域", "metastability clock domain crossing FPGA"),
    ("04_数字化测量_AD与计数器", "双积分ADC原理", "dual slope integrating ADC working animation"),
    ("04_数字化测量_AD与计数器", "逐次逼近ADC动画", "successive approximation ADC explained animation"),
    ("04_数字化测量_AD与计数器", "数字频率计闸门误差", "frequency counter measurement error gate time"),
    ("05_检测技术_电桥与热电偶", "惠斯通电桥应变测量", "Wheatstone bridge strain gauge measurement"),
    ("05_检测技术_电桥与热电偶", "热电偶原理与冷端补偿", "thermocouple cold junction compensation explained"),
    ("06_弱信号检测_锁定放大器", "锁定放大器原理", "lock-in amplifier explained noise measurement"),
    ("07_电磁场_麦氏方程与极化", "麦克斯韦方程组可视化", "Maxwell equations visualized divergence curl"),
    ("07_电磁场_麦氏方程与极化", "平面波与极化动画", "electromagnetic wave polarization animation"),
    ("08_DSP_z变换与FFT", "z变换与收敛域", "z transform region of convergence explained"),
    ("08_DSP_z变换与FFT", "FFT蝶形运算详解", "FFT butterfly diagram DIT explained"),
]

MAX_DUR = 2400  # 40 分钟，控制单视频体积


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    log("=== 考点补充下载开始 ===")
    seen = collect_existing_ids()
    results = []
    idx = 0
    ok = 0
    for category, cname, query in CURATED:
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
        idx += 1
        seen.add(picked["id"])
        try:
            rc = download_one(picked["url"], category, cname, idx)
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
