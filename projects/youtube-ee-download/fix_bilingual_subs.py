# -*- coding: utf-8 -*-
"""用本机小牛环境（faster_whisper）+ 免费翻译，补齐/修复中英字幕对照。"""
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

# 使用小牛自带 Python（含 faster_whisper / torch）
# 本脚本若被小牛 python 调用则直接可用
ROOTS = [
    Path(r"E:\YouTube精选_电子信息_补充_20260917"),
    Path(r"E:\YouTube精选_电子信息_进阶_20260917"),
]
OUT_LOG = Path(r"E:\YouTube精选_电子信息_补充_20260917\字幕修复日志.txt")
PROXY = "http://127.0.0.1:7897"

# 常用电子术语，机译后可作简单润色（可选）
GLOSSARY = {
    "Fourier transform": "傅里叶变换",
    "Laplace transform": "拉普拉斯变换",
    "convolution": "卷积",
    "bandwidth": "带宽",
    "modulation": "调制",
    "demodulation": "解调",
    "antenna": "天线",
    "impedance": "阻抗",
    "oscilloscope": "示波器",
    "transistor": "晶体管",
    "MOSFET": "MOSFET",
    "op amp": "运放",
    "operational amplifier": "运算放大器",
    "feedback": "反馈",
    "filter": "滤波器",
    "sampling": "采样",
    "aliasing": "混叠",
    "Nyquist": "奈奎斯特",
    "entropy": "熵",
    "cache": "缓存",
    "register": "寄存器",
    "pipeline": "流水线",
    "control system": "控制系统",
    "root locus": "根轨迹",
    "bode plot": "伯德图",
    "signal integrity": "信号完整性",
    "power supply": "电源",
    "buck converter": "Buck 变换器",
}


def log(msg):
    line = "[%s] %s" % (time.strftime("%H:%M:%S"), msg)
    print(line, flush=True)
    try:
        OUT_LOG.parent.mkdir(parents=True, exist_ok=True)
        with open(OUT_LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def parse_srt(text: str):
    text = text.replace("\r\n", "\n")
    blocks = []
    chunks = [c.strip() for c in text.split("\n\n") if c.strip()]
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


def has_cjk(s: str) -> bool:
    return bool(re.search(r"[一-鿿]", s))


def split_en_zh_from_bilingual(text: str):
    """Return list of (en, zh) per cue; if file looks bilingual."""
    pairs = []
    for b in parse_srt(text):
        lines = [x.strip() for x in b["text"].split("\n") if x.strip()]
        en_lines, zh_lines = [], []
        for line in lines:
            if has_cjk(line):
                zh_lines.append(line)
            else:
                en_lines.append(line)
        pairs.append((b, "\n".join(en_lines), "\n".join(zh_lines)))
    return pairs


def translate_batch(texts, sl="en", tl="zh-CN"):
    """Translate list of strings via Google translate web endpoint."""
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({
        "http": PROXY,
        "https": PROXY,
    }))
    # also allow direct if proxy fails
    results = []
    for t in texts:
        if not t.strip():
            results.append("")
            continue
        q = urllib.parse.quote(t)
        url = (
            "https://translate.googleapis.com/translate_a/single"
            "?client=gtx&sl=%s&tl=%s&dt=t&q=%s" % (sl, tl, q)
        )
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            data = opener.open(req, timeout=25).read().decode("utf-8", "ignore")
            # parse nested arrays: [[["译文","原文",...],...],...]
            import json
            arr = json.loads(data)
            parts = []
            if arr and isinstance(arr[0], list):
                for seg in arr[0]:
                    if isinstance(seg, list) and seg and isinstance(seg[0], str):
                        parts.append(seg[0])
            out = "".join(parts) if parts else t
            results.append(out)
        except Exception as e:
            # fallback without proxy
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                data = urllib.request.urlopen(req, timeout=25).read().decode("utf-8", "ignore")
                import json
                arr = json.loads(data)
                parts = []
                if arr and isinstance(arr[0], list):
                    for seg in arr[0]:
                        if isinstance(seg, list) and seg and isinstance(seg[0], str):
                            parts.append(seg[0])
                results.append("".join(parts) if parts else t)
            except Exception as e2:
                log("  translate fail: %s / %s" % (e, e2))
                results.append("")
        time.sleep(0.35)
    return results


def write_bilingual(path: Path, items):
    """items: list of (start, end, en, zh)"""
    lines = []
    for i, (start, end, en, zh) in enumerate(items, 1):
        body = []
        if en:
            body.append(en)
        if zh:
            body.append(zh)
        if not body:
            continue
        lines.append("%d\n%s --> %s\n%s\n" % (i, start, end, "\n".join(body)))
    path.write_text("\n".join(lines), encoding="utf-8")


def pick_en_srt(folder: Path, stem: str):
    candidates = []
    for p in folder.glob("*.srt"):
        name = p.name.lower()
        if not name.startswith(stem.lower()[:12]) and stem[:20].lower() not in name:
            # try match by video id last 11 of stem
            continue
        if ".bilingual" in name:
            continue
        if ".zh" in name:
            continue
        if ".en" in name or "en-orig" in name or name.endswith(".srt"):
            candidates.append(p)
    # also loose: any en srt in folder for same prefix
    if not candidates:
        for p in folder.glob("*.en*.srt"):
            if ".bilingual" in p.name.lower():
                continue
            candidates.append(p)
    if not candidates:
        for p in folder.glob("*.srt"):
            if ".zh" in p.name.lower() or ".bilingual" in p.name.lower():
                continue
            candidates.append(p)
    if not candidates:
        return None
    candidates.sort(key=lambda x: x.stat().st_size, reverse=True)
    return candidates[0]


def needs_zh(bi_path: Path, en_path: Path) -> bool:
    if not bi_path.exists():
        return True
    try:
        text = bi_path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return True
    pairs = split_en_zh_from_bilingual(text)
    if not pairs:
        return True
    zh_count = sum(1 for _, __, zh in pairs if zh)
    # 如果中文覆盖率低于 40% 则需要补
    return zh_count < max(3, int(len(pairs) * 0.4))


def transcribe_if_needed(mp4: Path, en_srt: Path):
    if en_srt and en_srt.exists() and en_srt.stat().st_size > 200:
        return en_srt
    # 用小牛环境 faster_whisper 转写
    try:
        from faster_whisper import WhisperModel
    except Exception as e:
        log("  faster_whisper unavailable: %s" % e)
        return en_srt
    log("  whisper transcribe %s" % mp4.name)
    try:
        model = WhisperModel("small", device="auto", compute_type="default")
        segments, info = model.transcribe(str(mp4), language="en", vad_filter=True)
        out = mp4.with_name(mp4.stem + ".en.srt")
        lines = []
        for i, seg in enumerate(segments, 1):
            s = format_ts(seg.start)
            e = format_ts(seg.end)
            lines.append("%d\n%s --> %s\n%s\n" % (i, s, e, seg.text.strip()))
        out.write_text("\n".join(lines), encoding="utf-8")
        log("  whisper -> %s (%d cues)" % (out.name, len(lines)))
        return out
    except Exception as e:
        log("  whisper fail: %s" % e)
        return en_srt


def format_ts(sec: float) -> str:
    if sec < 0:
        sec = 0
    ms = int(round(sec * 1000))
    h = ms // 3600000
    ms %= 3600000
    m = ms // 60000
    ms %= 60000
    s = ms // 1000
    ms %= 1000
    return "%02d:%02d:%02d,%03d" % (h, m, s, ms)


def process_root(root: Path):
    if not root.exists():
        log("skip missing %s" % root)
        return 0
    mp4s = [p for p in root.rglob("*.mp4") if not re.search(r"\.f\d+", p.stem)]
    log("root %s mp4=%d" % (root, len(mp4s)))
    done = 0
    for mp4 in mp4s:
        stem = mp4.stem
        folder = mp4.parent
        bi = folder / (stem + ".bilingual.srt")
        en = pick_en_srt(folder, stem)
        # 如果 bilingual 存在且中文够，跳过
        if bi.exists() and not needs_zh(bi, en):
            log("ok %s" % bi.name)
            continue

        en = transcribe_if_needed(mp4, en if en else folder / (stem + ".en.srt"))
        if not en or not en.exists():
            log("no en srt for %s" % mp4.name)
            continue
        try:
            en_text = en.read_text(encoding="utf-8", errors="ignore")
        except Exception as e:
            log("read en fail %s" % e)
            continue
        cues = parse_srt(en_text)
        if not cues:
            log("empty en %s" % en.name)
            continue
        log("translate %s cues=%d" % (mp4.name, len(cues)))
        ens = [c["text"].replace("\n", " ").strip() for c in cues]
        zhs = translate_batch(ens)
        items = []
        for c, en_t, zh_t in zip(cues, ens, zhs):
            items.append((c["start"], c["end"], en_t, zh_t))
        write_bilingual(bi, items)
        # 同时写一份纯中文
        zh_only = folder / (stem + ".zh.srt")
        write_bilingual(zh_only, [(s, e, "", z) for s, e, en_t, z in items])
        done += 1
        log("wrote %s + zh" % bi.name)
        time.sleep(0.5)
    return done


def main():
    log("start subtitle fix")
    total = 0
    for root in ROOTS:
        total += process_root(root)
    log("done fixed=%d" % total)


if __name__ == "__main__":
    main()
