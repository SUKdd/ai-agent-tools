# -*- coding: utf-8 -*-
"""重试下载：先视频后字幕，使用新版 yt-dlp，避开 H 盘已有的 ID。"""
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

# 从上一轮搜索结果整理的精选列表（已排除 H 盘重复）
ITEMS = [
    ("01_概率与随机信号", "概率与贝叶斯直观理解", "HZGCoVF3YvM"),
    ("01_概率与随机信号", "随机信号与噪声入门", "2tAMX0wOKKU"),
    ("02_电磁场与微波", "电磁场可视化入门", "XoVW7CRR5JY"),
    ("02_电磁场与微波", "天线如何工作", "ks8RQ9CD72Q"),
    ("03_模拟电路进阶", "运放为什么这样工作", "idJEMYhrIfs"),
    ("03_模拟电路进阶", "反馈与稳定性直观", "M8XaJdii3zY"),
    ("04_数字信号处理", "数字滤波器FIR与IIR", "9yNQBWKRSs4"),
    ("04_数字信号处理", "采样与混叠", "IZJQXlbm2dU"),
    ("05_通信原理", "调制解调QAM与PSK", "8e4Sf6rL3zk"),
    ("05_通信原理", "香农极限与信息论", "1afrzErFy_k"),
    ("06_嵌入式与计算机", "单片机与寄存器入门", "Vw7pzzdusWA"),
    ("06_嵌入式与计算机", "总线与存储层次", "JogSnkvENr0"),
    ("07_工程实践", "示波器怎么用", "lSHAE_Y6snc"),
    ("07_工程实践", "PCB设计流程", "MsdJgEinb34"),
    ("07_工程实践", "焊接与调试习惯", "6rmErwU5E-k"),
    ("08_半导体与器件", "二极管与能带", "6VSUshhCpYg"),
    ("08_半导体与器件", "MOSFET开关原理", "o4_NeqlJgOs"),
    ("09_学术与职业", "如何读工程论文", "WVv2jWXW0K4"),
    ("09_学术与职业", "电子信息就业方向", "y4JM71TeGlY"),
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
    return subprocess.run(
        cmd,
        capture_output=True,
        timeout=timeout,
        env=env,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def safe_name(s):
    for ch in '\\/:*?"<>|':
        s = s.replace(ch, "_")
    return s.strip()


def has_video(folder, vid):
    return list(Path(folder).glob("*%s*.mp4" % vid)) + list(Path(folder).glob("*%s*.mkv" % vid))


def download_video(url, outtmpl):
    cmd = [
        YTDLP,
        "--proxy", PROXY,
        "--no-update",
        "-f", "bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=720]+bestaudio/best[height<=720]/best",
        "--merge-output-format", "mp4",
        "--retries", "8",
        "--fragment-retries", "8",
        "--sleep-requests", "1.5",
        "--sleep-interval", "2",
        "--max-sleep-interval", "8",
        "--newline",
        "--no-playlist",
        "--ffmpeg-location", FFMPEG,
        "-o", outtmpl,
        url,
    ]
    r = run(cmd, timeout=2400)
    return r.returncode, (r.stderr or "")


def download_subs(url, outtmpl):
    # only request en + zh-Hans, ignore failures
    cmd = [
        YTDLP,
        "--proxy", PROXY,
        "--no-update",
        "--skip-download",
        "--write-subs",
        "--write-auto-subs",
        "--sub-langs", "en,zh-Hans,zh-CN,zh",
        "--sub-format", "srt/best",
        "--sleep-requests", "3",
        "--sleep-interval", "3",
        "--max-sleep-interval", "10",
        "--retries", "6",
        "--no-playlist",
        "-o", outtmpl,
        url,
    ]
    r = run(cmd, timeout=300)
    return r.returncode, (r.stderr or "")


def merge_bilingual(folder, base_stem):
    """If en.srt and zh.srt exist, create a simple bilingual srt."""
    en = None
    zh = None
    for p in Path(folder).glob(base_stem + "*.srt"):
        name = p.name.lower()
        if ".zh" in name or "zh-hans" in name or "zh-cn" in name:
            if zh is None or len(p.read_text(encoding="utf-8", errors="ignore")) > len(zh.read_text(encoding="utf-8", errors="ignore")):
                zh = p
        elif ".en" in name:
            if en is None or len(p.read_text(encoding="utf-8", errors="ignore")) > len(en.read_text(encoding="utf-8", errors="ignore")):
                en = p
    if not en or not zh:
        return None
    try:
        en_txt = en.read_text(encoding="utf-8", errors="ignore")
        zh_txt = zh.read_text(encoding="utf-8", errors="ignore")
        en_blocks = parse_srt(en_txt)
        zh_blocks = parse_srt(zh_txt)
        if not en_blocks:
            return None
        out_lines = []
        zh_map = {}
        for b in zh_blocks:
            zh_map[b["i"]] = b["text"]
        for b in en_blocks:
            zh_t = zh_map.get(b["i"], "")
            if not zh_t:
                # fallback sequential
                pass
            text = b["text"] + ("\n" + zh_t if zh_t else "")
            out_lines.append("%d\n%s --> %s\n%s\n" % (b["i"], b["start"], b["end"], text))
        outp = Path(folder) / (base_stem + ".bilingual.srt")
        outp.write_text("\n".join(out_lines), encoding="utf-8")
        return str(outp)
    except Exception as e:
        log("  双语合并失败: %s" % e)
        return None


def parse_srt(text):
    blocks = []
    chunks = [c.strip() for c in text.replace("\r\n", "\n").split("\n\n") if c.strip()]
    for idx, ch in enumerate(chunks, 1):
        lines = ch.split("\n")
        if len(lines) < 2:
            continue
        # find time line
        t_i = None
        for i, line in enumerate(lines):
            if "-->" in line:
                t_i = i
                break
        if t_i is None:
            continue
        start, end = [x.strip() for x in lines[t_i].split("-->")]
        body = "\n".join(lines[t_i + 1:]).strip()
        try:
            n = int(lines[0]) if lines[0].isdigit() else idx
        except Exception:
            n = idx
        blocks.append({"i": n, "start": start, "end": end, "text": body})
    return blocks


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    log("开始重试下载，yt-dlp=%s" % YTDLP)
    results = []
    for i, (category, cname, vid) in enumerate(ITEMS, 1):
        folder = OUT / category
        folder.mkdir(parents=True, exist_ok=True)
        url = "https://www.youtube.com/watch?v=%s" % vid
        stem = "%02d_%s_%s" % (i, safe_name(cname), vid)
        outtmpl = str(folder / (stem + ".%(ext)s"))
        log("=== %s / %s (%s)" % (category, cname, vid))
        existing = has_video(folder, vid)
        if existing:
            log("  已存在视频: %s" % existing[0].name)
            rc_v = 0
        else:
            rc_v, err = download_video(url, outtmpl)
            log("  视频 rc=%s" % rc_v)
            if rc_v != 0:
                tail = [x for x in (err or "").splitlines() if x.strip()][-4:]
                for t in tail:
                    log("  " + t[:220])
                # retry once after delay
                log("  等待 20s 后重试视频…")
                time.sleep(20)
                rc_v, err = download_video(url, outtmpl)
                log("  重试 rc=%s" % rc_v)

        # subtitles
        rc_s, err_s = download_subs(url, outtmpl)
        log("  字幕 rc=%s" % rc_s)
        if rc_s != 0:
            tail = [x for x in (err_s or "").splitlines() if x.strip()][-3:]
            for t in tail:
                log("  " + t[:220])

        bilingual = merge_bilingual(folder, stem)
        files = [str(p) for p in folder.glob(stem + "*")]
        has_mp4 = any(p.endswith(".mp4") for p in files)
        results.append({
            "category": category,
            "name": cname,
            "video_id": vid,
            "url": url,
            "video_rc": rc_v,
            "sub_rc": rc_s,
            "bilingual": bilingual,
            "files": files,
            "status": "ok" if has_mp4 else "fail",
        })
        time.sleep(8)

    REPORT.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    ok = sum(1 for r in results if r["status"] == "ok")
    log("完成：成功视频 %s/%s" % (ok, len(results)))
    log("报告: %s" % REPORT)


if __name__ == "__main__":
    main()
