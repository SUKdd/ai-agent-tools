# -*- coding: utf-8 -*-
"""快速补齐中英字幕并嵌入 MP4。已有中文的只做 BOM+嵌入；缺中文的批量翻译。"""
import concurrent.futures as cf
import json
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
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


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
    path.write_bytes(b"\xef\xbb\xbf" + ("\n".join(lines)).encode("utf-8"))


def translate_many(texts):
    """Translate list with thread pool."""
    def one(text):
        if not text.strip():
            return ""
        q = urllib.parse.quote(text)
        url = ("https://translate.googleapis.com/translate_a/single"
               "?client=gtx&sl=en&tl=zh-CN&dt=t&q=" + q)
        for proxied in (True, False):
            try:
                handler = {"http": PROXY, "https": PROXY} if proxied else {}
                opener = urllib.request.build_opener(urllib.request.ProxyHandler(handler))
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                data = opener.open(req, timeout=25).read().decode("utf-8", "ignore")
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

    out = [None] * len(texts)
    with cf.ThreadPoolExecutor(max_workers=6) as ex:
        futs = {ex.submit(one, t): i for i, t in enumerate(texts)}
        for fut in cf.as_completed(futs):
            i = futs[fut]
            try:
                out[i] = fut.result()
            except Exception:
                out[i] = ""
    return out


def collect_pairs(bi_path, en_path):
    """Return list of (start,end,en,zh)"""
    items = []
    if bi_path.exists():
        raw = bi_path.read_bytes()
        if raw.startswith(b"\xef\xbb\xbf"):
            text = raw.decode("utf-8-sig", errors="ignore")
        else:
            try:
                text = raw.decode("utf-8")
            except Exception:
                text = raw.decode("gbk", errors="ignore")
        for c in parse_srt(text):
            lines = [x.strip() for x in c["text"].split("\n") if x.strip()]
            en_l, zh_l = [], []
            for line in lines:
                (zh_l if has_cjk(line) else en_l).append(line)
            items.append((c["start"], c["end"], " ".join(en_l), " ".join(zh_l)))
        return items
    if en_path and en_path.exists():
        raw = en_path.read_bytes()
        try:
            text = raw.decode("utf-8-sig", errors="ignore") if raw.startswith(b"\xef\xbb\xbf") else raw.decode("utf-8", errors="ignore")
        except Exception:
            text = raw.decode("gbk", errors="ignore")
        for c in parse_srt(text):
            items.append((c["start"], c["end"], c["text"].replace("\n", " ").strip(), ""))
        return items
    return []


def mux(mp4, bi):
    out = mp4.with_name(mp4.stem + "_CNEN.mp4")
    if out.exists() and out.stat().st_size > 200000:
        return True
    cmd = [FFMPEG, "-y", "-i", str(mp4), "-i", str(bi),
           "-map", "0:v:0", "-map", "0:a?", "-map", "1:0",
           "-c", "copy", "-c:s", "mov_text",
           "-metadata:s:s:0", "language=chi", "-metadata:s:s:0", "title=EN+ZH",
           "-disposition:s:0", "default", "-movflags", "+faststart", str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    ok = out.exists() and out.stat().st_size > 200000
    log("  mux %s rc=%s ok=%s" % (out.name, r.returncode, ok))
    return ok


def process_video(mp4: Path):
    folder, stem = mp4.parent, mp4.stem
    bi = folder / (stem + ".bilingual.srt")
    en = folder / (stem + ".en.srt")
    if not en.exists():
        # loose search
        cands = [p for p in folder.glob(stem[:20] + "*.srt") if ".zh" not in p.name.lower() and ".bilingual" not in p.name.lower()]
        if cands:
            en = max(cands, key=lambda p: p.stat().st_size)
    items = collect_pairs(bi, en)
    if not items:
        log("  no cues %s" % mp4.name)
        return False
    need_idx = [i for i, it in enumerate(items) if it[2] and not it[3]]
    if need_idx:
        log("  translate %s missing_zh=%d/%d" % (mp4.name, len(need_idx), len(items)))
        src = [items[i][2] for i in need_idx]
        zhs = translate_many(src)
        for i, z in zip(need_idx, zhs):
            s, e, en_t, _ = items[i]
            items[i] = (s, e, en_t, z)
            time.sleep(0.05)
    else:
        log("  zh ready %s (%d cues)" % (mp4.name, len(items)))

    cues = []
    for s, e, en_t, zh_t in items:
        body = "\n".join([x for x in (en_t, zh_t) if x])
        if body:
            cues.append({"start": s, "end": e, "text": body})
    if not cues:
        return False
    write_srt(bi, cues)
    return mux(mp4, bi)


def main():
    log("fast mux start")
    total = okc = 0
    for root in ROOTS:
        if not root.exists():
            continue
        mp4s = [p for p in root.rglob("*.mp4")
                if not re.search(r"\.f\d+", p.stem) and "_CNEN" not in p.stem]
        log("scan %s => %d" % (root, len(mp4s)))
        for mp4 in mp4s:
            total += 1
            try:
                if process_video(mp4):
                    okc += 1
            except Exception as e:
                log("  fail %s: %s" % (mp4.name, e))
    log("done %s/%s" % (okc, total))


if __name__ == "__main__":
    main()
