# -*- coding: utf-8 -*-
"""1) 字幕统一 UTF-8 BOM 2) 缺中文则机器翻译 3) 软字幕嵌入 MP4"""
import json
import os
import re
import subprocess
import time
import urllib.parse
import urllib.request
from pathlib import Path

FFMPEG = r"D:\Download\小牛视频翻译GPU版本CUDA129\tools\yt-dlp\ffmpeg.exe"
PROXY = "http://127.0.0.1:7897"
ROOTS = [
    Path(r"E:\YouTube精选_电子信息_补充_20260917"),
    Path(r"E:\YouTube精选_电子信息_进阶_20260917"),
]
LOG = Path(r"E:\YouTube精选_电子信息_补充_20260917\字幕嵌入日志.txt")


def log(msg):
    line = "[%s] %s" % (time.strftime("%H:%M:%S"), msg)
    print(line, flush=True)
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def has_cjk(s):
    return bool(re.search(r"[一-鿿]", s))


def parse_srt(text):
    text = text.replace("\r\n", "\n")
    out = []
    for idx, ch in enumerate([c.strip() for c in text.split("\n\n") if c.strip()], 1):
        lines = ch.split("\n")
        t = None
        for i, line in enumerate(lines):
            if "-->" in line:
                t = i
                break
        if t is None:
            continue
        start, end = [x.strip() for x in lines[t].split("-->")]
        body = "\n".join(lines[t + 1:]).strip()
        n = int(lines[0]) if lines[0].strip().isdigit() else idx
        out.append({"i": n, "start": start, "end": end, "text": body})
    return out


def write_srt(path, cues):
    lines = []
    for i, c in enumerate(cues, 1):
        if not c["text"].strip():
            continue
        lines.append("%d\n%s --> %s\n%s\n" % (i, c["start"], c["end"], c["text"]))
    data = "\n".join(lines)
    # UTF-8 BOM，便于 Windows 播放器识别
    path.write_bytes(b"\xef\xbb\xbf" + data.encode("utf-8"))


def translate_one(text):
    if not text.strip():
        return ""
    q = urllib.parse.quote(text)
    url = ("https://translate.googleapis.com/translate_a/single"
           "?client=gtx&sl=en&tl=zh-CN&dt=t&q=" + q)
    for use_proxy in (True, False):
        try:
            if use_proxy:
                opener = urllib.request.build_opener(
                    urllib.request.ProxyHandler({"http": PROXY, "https": PROXY}))
            else:
                opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            data = opener.open(req, timeout=20).read().decode("utf-8", "ignore")
            arr = json.loads(data)
            parts = []
            if arr and isinstance(arr[0], list):
                for seg in arr[0]:
                    if isinstance(seg, list) and seg and isinstance(seg[0], str):
                        parts.append(seg[0])
            if parts:
                return "".join(parts)
        except Exception:
            continue
    return ""


def ensure_bilingual(mp4: Path):
    folder = mp4.parent
    stem = mp4.stem
    bi = folder / (stem + ".bilingual.srt")
    en = None
    zh = None
    for p in folder.glob(stem + "*.srt"):
        name = p.name.lower()
        if ".bilingual" in name:
            continue
        if ".zh" in name:
            if zh is None or p.stat().st_size > zh.stat().st_size:
                zh = p
        elif ".en" in name or name.endswith(".srt"):
            if en is None or p.stat().st_size > en.stat().st_size:
                en = p

    cues_out = []

    if bi.exists():
        try:
            text = bi.read_text(encoding="utf-8-sig", errors="ignore")
        except Exception:
            text = bi.read_text(encoding="gbk", errors="ignore")
        for c in parse_srt(text):
            lines = [x.strip() for x in c["text"].split("\n") if x.strip()]
            en_l, zh_l = [], []
            for line in lines:
                (zh_l if has_cjk(line) else en_l).append(line)
            en_t = " ".join(en_l)
            zh_t = " ".join(zh_l)
            if en_t and not zh_t:
                zh_t = translate_one(en_t)
                time.sleep(0.3)
            body = "\n".join([x for x in (en_t, zh_t) if x])
            cues_out.append({"i": c["i"], "start": c["start"], "end": c["end"], "text": body})
    elif en and en.exists():
        try:
            text = en.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            text = en.read_text(encoding="gbk", errors="ignore")
        for c in parse_srt(text):
            en_t = c["text"].replace("\n", " ").strip()
            zh_t = translate_one(en_t) if en_t else ""
            time.sleep(0.3)
            body = "\n".join([x for x in (en_t, zh_t) if x])
            cues_out.append({"i": c["i"], "start": c["start"], "end": c["end"], "text": body})
    else:
        return None

    if not cues_out:
        return None
    write_srt(bi, cues_out)
    # 纯中文
    write_srt(folder / (stem + ".zh.srt"),
              [{"i": c["i"], "start": c["start"], "end": c["end"],
                "text": "\n".join(x for x in c["text"].split("\n") if has_cjk(x))}
               for c in cues_out])
    # 纯英文
    write_srt(folder / (stem + ".en.clean.srt"),
              [{"i": c["i"], "start": c["start"], "end": c["end"],
                "text": "\n".join(x for x in c["text"].split("\n") if not has_cjk(x))}
               for c in cues_out])
    return bi


def mux_subs(mp4: Path, bi: Path):
    """把双语字幕软封装进 mp4（保留原视频，输出 _CNEN.mp4）"""
    out = mp4.with_name(mp4.stem + "_CNEN.mp4")
    if out.exists() and out.stat().st_size > mp4.stat().st_size * 0.5:
        log("skip mux exists %s" % out.name)
        return True
    cmd = [
        FFMPEG, "-y",
        "-i", str(mp4),
        "-i", str(bi),
        "-map", "0:v:0", "-map", "0:a?", "-map", "1:0",
        "-c", "copy",
        "-c:s", "mov_text",
        "-metadata:s:s:0", "language=chi",
        "-metadata:s:s:0", "title=中英对照",
        "-disposition:s:0", "default",
        "-movflags", "+faststart",
        str(out),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    ok = r.returncode == 0 and out.exists() and out.stat().st_size > 100000
    log("mux %s -> %s rc=%s ok=%s" % (mp4.name, out.name, r.returncode, ok))
    if not ok:
        tail = (r.stderr or "").splitlines()[-4:]
        for t in tail:
            log("  " + t[:200])
    return ok


def main():
    log("start bilingual fix + mux")
    count = 0
    for root in ROOTS:
        if not root.exists():
            continue
        mp4s = [p for p in root.rglob("*.mp4")
                if not re.search(r"\.f\d+", p.stem) and "_CNEN" not in p.stem]
        log("%s => %d videos" % (root, len(mp4s)))
        for mp4 in mp4s:
            try:
                bi = ensure_bilingual(mp4)
                if not bi:
                    log("no sub source %s" % mp4.name)
                    continue
                if mux_subs(mp4, bi):
                    count += 1
            except Exception as e:
                log("fail %s: %s" % (mp4.name, e))
    log("done muxed=%d" % count)


if __name__ == "__main__":
    main()
