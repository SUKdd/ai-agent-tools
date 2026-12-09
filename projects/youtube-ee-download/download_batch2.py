# -*- coding: utf-8 -*-
"""第二批：更大流量用途 — 1080p、含较长公开课/专题，避开 E/H 已有 ID。"""
import json
import os
import re
import subprocess
import time
from pathlib import Path

YTDLP = r"D:\Download\小牛视频翻译GPU版本CUDA129\tools\py\Scripts\yt-dlp.exe"
FFMPEG = r"D:\Download\小牛视频翻译GPU版本CUDA129\tools\yt-dlp\ffmpeg.exe"
PROXY = "http://127.0.0.1:7897"
OUT = Path(r"E:\YouTube精选_电子信息_进阶_20260917")
LOG = OUT / "下载日志.txt"
REPORT = OUT / "下载验收.json"

EXISTING = {
    # E batch1
    "HZGCoVF3YvM", "2tAMX0wOKKU", "XoVW7CRR5JY", "ks8RQ9CD72Q", "idJEMYhrIfs",
    "M8XaJdii3zY", "9yNQBWKRSs4", "IZJQXlbm2dU", "8e4Sf6rL3zk", "1afrzErFy_k",
    "Vw7pzzdusWA", "JogSnkvENr0", "lSHAE_Y6snc", "MsdJgEinb34", "6rmErwU5E-k",
    "6VSUshhCpYg", "o4_NeqlJgOs", "WVv2jWXW0K4", "y4JM71TeGlY",
    # H
    "spUNpyF58BY", "r6sGWTCMz2k", "KuXjwB4LzSA", "j0wJBEZdwLs", "h7apO7q16V0",
    "oI_X2cMHNe0", "sTu3LwpF6XI", "fCbAafKLqC8", "LnzuMJLZRdU", "_Pqfjer8-O4",
    "dX9CGRZwD-w", "1I1vxu5qIUM", "_ZKNOKHpqE4", "UR0hOmjaHp0", "Mbx5IMICS_Y",
    "GK2pZ_oVU1o", "aircAruvnKk", "MBnnXbOM5S4", "fVO7LOhfn0w", "l58uYZi-xjk",
    "wKZYnHKyx7I", "kYhaqsCxltE", "k0zeegbCa38", "5BqqNbjDDTQ", "e4SKXvU4SGE",
    "RgnVjbq5nxg", "R-ciofN3rT8",
}

# (分类, 中文名, 搜索词, 最长秒数, 数量)
CURATED = [
    ("01_控制理论进阶", "根轨迹直观理解", "root locus explained control systems", 1800, 1),
    ("01_控制理论进阶", "伯德图与稳定性", "bode plot gain margin phase margin explained", 2400, 1),
    ("01_控制理论进阶", "状态空间与现代控制", "state space control systems intro", 2700, 1),
    ("02_电磁场进阶", "麦克斯韦方程组直观", "maxwell equations explained visually", 2400, 1),
    ("02_电磁场进阶", "电磁波如何传播", "how electromagnetic waves propagate", 1800, 1),
    ("02_电磁场进阶", "传输线与阻抗匹配", "transmission line impedance matching explained", 2400, 1),
    ("03_通信系统", "OFDM 如何工作", "OFDM explained how it works", 2400, 1),
    ("03_通信系统", "纠错编码入门", "error correcting codes hamming explained", 1800, 1),
    ("03_通信系统", "数字通信系统框架", "digital communication system overview block diagram", 2700, 1),
    ("04_数字逻辑与体系结构", "FPGA 与 Verilog 入门", "FPGA verilog beginner explained", 2400, 1),
    ("04_数字逻辑与体系结构", "流水线与指令集", "cpu pipeline instruction set architecture explained", 2400, 1),
    ("04_数字逻辑与体系结构", "计算机体系结构公开课", "computer architecture lecture cache pipeline", 3600, 1),
    ("05_信号完整性与PCB", "信号完整性入门", "signal integrity PCB beginner", 2400, 1),
    ("05_信号完整性与PCB", "高速差分对与眼图", "differential pairs eye diagram high speed", 2400, 1),
    ("06_电源与功率电子", "开关电源基础", "switch mode power supply basics explained", 2400, 1),
    ("06_电源与功率电子", "Buck 变换器原理", "buck converter how it works explained", 1800, 1),
    ("07_嵌入式进阶", "中断与实时系统", "interrupts real time embedded systems explained", 2400, 1),
    ("07_嵌入式进阶", "SPI I2C UART 对比", "SPI I2C UART comparison explained", 1800, 1),
    ("08_机器学习与电子", "神经网络反向传播", "backpropagation neural network explained visually", 2400, 1),
    ("08_机器学习与电子", "卷积与图像处理", "convolution image processing computer vision explained", 2400, 1),
    ("08_机器学习与电子", "嵌入式机器学习入门", "tinyml embedded machine learning intro", 2400, 1),
    ("09_仪器与实验", "频谱分析仪入门", "spectrum analyzer basics explained", 1800, 1),
    ("09_仪器与实验", "网络分析与 S 参数", "S parameters network analyzer explained", 2400, 1),
    ("10_数学与算法", "线性代数在工程中", "linear algebra for engineers applications", 2700, 1),
    ("10_数学与算法", "复变函数留数应用", "residue theorem complex analysis engineering", 2400, 1),
    ("10_数学与算法", "最优化与最小二乘", "least squares optimization explained engineers", 2400, 1),
    ("11_经典科普升级", "半导体工厂全流程", "semiconductor fab process explained full", 3000, 1),
    ("11_经典科普升级", "GPU 如何并行计算", "GPU parallel computing explained", 2400, 1),
    ("11_经典科普升级", "5G 物理层简介", "5G physical layer explained", 2400, 1),
    ("12_科研与英语", "如何做工程展示", "how to give engineering presentation research", 1800, 1),
    ("12_科研与英语", "学术写作句型", "academic writing tips engineering papers", 1800, 1),
]


def log(msg):
    line = "[%s] %s" % (time.strftime("%Y-%m-%d %H:%M:%S"), msg)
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


def search(query, n=10, max_dur=3600):
    cmd = [YTDLP, "--proxy", PROXY, "--no-update", "--flat-playlist", "--dump-json",
           "--playlist-end", str(n), "ytsearch%s:%s" % (n, query)]
    r = run(cmd, timeout=150)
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
        if dur and max_dur and dur > max_dur:
            continue
        items.append({"id": vid, "title": j.get("title") or query, "duration": dur,
                      "url": "https://www.youtube.com/watch?v=%s" % vid})
    return items


def safe_name(s):
    for ch in '\\/:*?"<>|':
        s = s.replace(ch, "_")
    return s.strip()


def download_video(url, outtmpl):
    # prefer 1080p this round to use bandwidth
    fmt = ("bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/"
           "bestvideo[height<=1080]+bestaudio/best[height<=1080]/best")
    cmd = [YTDLP, "--proxy", PROXY, "--no-update", "-f", fmt,
           "--merge-output-format", "mp4",
           "--retries", "8", "--fragment-retries", "8",
           "--sleep-requests", "1.2", "--sleep-interval", "2", "--max-sleep-interval", "8",
           "--newline", "--no-playlist", "--ffmpeg-location", FFMPEG, "-o", outtmpl, url]
    r = run(cmd, timeout=3600)
    return r.returncode, (r.stderr or "")


def download_subs(url, outtmpl):
    cmd = [YTDLP, "--proxy", PROXY, "--no-update", "--skip-download",
           "--write-subs", "--write-auto-subs",
           "--sub-langs", "en,zh-Hans,zh-CN,zh",
           "--sub-format", "srt/best",
           "--sleep-requests", "2.5", "--sleep-interval", "2.5",
           "--max-sleep-interval", "8", "--retries", "5",
           "--no-playlist", "-o", outtmpl, url]
    r = run(cmd, timeout=400)
    return r.returncode, (r.stderr or "")


def parse_srt(text):
    blocks = []
    chunks = [c.strip() for c in text.replace("\r\n", "\n").split("\n\n") if c.strip()]
    for idx, ch in enumerate(chunks, 1):
        lines = ch.split("\n")
        t_i = None
        for i, line in enumerate(lines):
            if "-->" in line:
                t_i = i
                break
        if t_i is None:
            continue
        start, end = [x.strip() for x in lines[t_i].split("-->")]
        body = "\n".join(lines[t_i + 1:]).strip()
        n = int(lines[0]) if lines[0].strip().isdigit() else idx
        blocks.append({"i": n, "start": start, "end": end, "text": body})
    return blocks


def merge_bilingual(folder, stem):
    en = zh = None
    for p in Path(folder).glob(stem + "*.srt"):
        name = p.name.lower()
        if name.endswith(".bilingual.srt"):
            continue
        if ".zh" in name:
            if zh is None or p.stat().st_size > zh.stat().st_size:
                zh = p
        elif ".en" in name:
            if en is None or p.stat().st_size > en.stat().st_size:
                en = p
    if not en:
        return None
    try:
        en_b = parse_srt(en.read_text(encoding="utf-8", errors="ignore"))
        zh_b = parse_srt(zh.read_text(encoding="utf-8", errors="ignore")) if zh else []
        zmap = {b["i"]: b["text"] for b in zh_b}
        out = []
        for b in en_b:
            extra = zmap.get(b["i"], "")
            body = b["text"] + ("\n" + extra if extra else "")
            out.append("%d\n%s --> %s\n%s\n" % (b["i"], b["start"], b["end"], body))
        op = Path(folder) / (stem + ".bilingual.srt")
        op.write_text("\n".join(out), encoding="utf-8")
        return str(op)
    except Exception as e:
        log("  bilingual fail: %s" % e)
        return None


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    log("batch2 out=%s proxy=%s" % (OUT, PROXY))
    results = []
    seen = set(EXISTING)
    idx = 0

    for category, cname, query, max_dur, take in CURATED:
        log("=== %s | %s | %s" % (category, cname, query))
        try:
            cands = search(query, n=10, max_dur=max_dur)
        except Exception as e:
            log("search fail %s" % e)
            cands = []
        if not cands:
            log("no candidates")
            results.append({"category": category, "name": cname, "status": "empty"})
            continue

        picked = None
        for c in cands:
            if c["id"] in seen:
                continue
            picked = c
            break
        if not picked:
            results.append({"category": category, "name": cname, "status": "dup"})
            continue
        seen.add(picked["id"])
        idx += 1

        folder = OUT / category
        folder.mkdir(parents=True, exist_ok=True)
        stem = "%02d_%s_%s" % (idx, safe_name(cname), picked["id"])
        outtmpl = str(folder / (stem + ".%(ext)s"))
        url = picked["url"]

        rc_v, err_v = download_video(url, outtmpl)
        log("  video rc=%s" % rc_v)
        if rc_v != 0:
            for t in (err_v or "").splitlines()[-3:]:
                log("  " + t[:220])
            time.sleep(15)
            rc_v, err_v = download_video(url, outtmpl)
            log("  video retry rc=%s" % rc_v)

        rc_s, err_s = download_subs(url, outtmpl)
        log("  sub rc=%s" % rc_s)
        bilingual = merge_bilingual(folder, stem)

        # merge fragments if needed
        vids = list(folder.glob(stem + ".f*.mp4"))
        auds = list(folder.glob(stem + ".f*.m4a")) + list(folder.glob(stem + ".m4a"))
        final = folder / (stem + ".mp4")
        if vids and auds and (not final.exists() or final.stat().st_size < 200000):
            cmd = [FFMPEG, "-y", "-i", str(vids[0]), "-i", str(auds[0]),
                   "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                   "-movflags", "+faststart", str(final)]
            try:
                subprocess.run(cmd, capture_output=True, timeout=600)
                log("  merged -> %s" % final.name)
            except Exception as e:
                log("  merge fail %s" % e)
        files = [str(p) for p in folder.glob(stem + "*") if p.suffix in (".mp4", ".srt", ".m4a")]
        has_mp4 = final.exists() or any(p.endswith(".mp4") for p in files)
        results.append({
            "category": category,
            "name": cname,
            "video_id": picked["id"],
            "title": picked["title"],
            "url": url,
            "duration": picked.get("duration"),
            "video_rc": rc_v,
            "sub_rc": rc_s,
            "bilingual": bilingual,
            "status": "ok" if has_mp4 else "fail",
            "files": files,
        })
        EXISTING.add(picked["id"])
        time.sleep(10)

    REPORT.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    ok = sum(1 for r in results if r.get("status") == "ok")
    log("done ok=%s/%s" % (ok, len(results)))


if __name__ == "__main__":
    main()
