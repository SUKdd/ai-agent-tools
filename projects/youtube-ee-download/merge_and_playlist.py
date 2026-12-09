# -*- coding: utf-8 -*-
"""把 E 盘分段 mp4+m4a 合并成最终 mp4，并尽量生成双语字幕。"""
import re
import subprocess
from pathlib import Path

ROOT = Path(r"E:\YouTube精选_电子信息_补充_20260917")
FFMPEG = r"D:\Download\小牛视频翻译GPU版本CUDA129\tools\yt-dlp\ffmpeg.exe"
FFPROBE = r"D:\Download\小牛视频翻译GPU版本CUDA129\tools\yt-dlp\ffprobe.exe"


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


def make_bilingual(stem_path: Path):
    folder = stem_path.parent
    stem = stem_path.name  # without ext
    en = zh = None
    for p in folder.glob(stem + "*.srt"):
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
    out = folder / (stem + ".bilingual.srt")
    try:
        en_b = parse_srt(en.read_text(encoding="utf-8", errors="ignore"))
        zh_b = parse_srt(zh.read_text(encoding="utf-8", errors="ignore")) if zh else []
        zh_map = {b["i"]: b["text"] for b in zh_b}
        lines = []
        for b in en_b:
            extra = zh_map.get(b["i"], "")
            text = b["text"] + ("\n" + extra if extra else "")
            lines.append("%d\n%s --> %s\n%s\n" % (b["i"], b["start"], b["end"], text))
        out.write_text("\n".join(lines), encoding="utf-8")
        return out
    except Exception as e:
        print("bilingual fail", stem, e)
        return None


def merge_pair(vpath: Path, apath: Path, outpath: Path):
    cmd = [
        FFMPEG, "-y",
        "-i", str(vpath),
        "-i", str(apath),
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart",
        str(outpath),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode


def main():
    # group by stem without format id
    # e.g. 01_概率..._HZGCoVF3YvM.f398.mp4 -> base 01_..._HZGCoVF3YvM
    pattern = re.compile(r"^(?P<base>.+)\.f\d+(?:-\d+)?\.(?P<ext>mp4|m4a)$", re.I)
    groups = {}
    for p in ROOT.rglob("*"):
        if not p.is_file():
            continue
        m = pattern.match(p.name)
        if not m:
            continue
        base = m.group("base")
        key = str(p.parent / base)
        groups.setdefault(key, {})[m.group("ext").lower()] = p

    playlist = []
    for key, parts in sorted(groups.items()):
        base = Path(key)
        final = base.with_suffix(".mp4")
        print("group", base.name, "parts", list(parts))
        if "mp4" in parts and "m4a" in parts:
            if final.exists() and final.stat().st_size > 100000:
                print("  already merged", final.name)
            else:
                rc = merge_pair(parts["mp4"], parts["m4a"], final)
                print("  merge rc", rc)
            # keep format files or remove after success
            if final.exists() and final.stat().st_size > 100000:
                try:
                    parts["mp4"].unlink(missing_ok=True)
                    parts["m4a"].unlink(missing_ok=True)
                except Exception:
                    pass
        elif "mp4" in parts and "m4a" not in parts:
            # video-only or already complete
            if not final.exists():
                try:
                    parts["mp4"].replace(final)
                except Exception:
                    final = parts["mp4"]
            print("  video-only/use", final.name)
        bi = make_bilingual(base)
        if final.exists():
            playlist.append((base.parent.name, final, bi))

    # write m3u
    m3u = ROOT / "按推荐顺序播放.m3u"
    order_pref = [
        "04_数字信号处理", "05_通信原理", "03_模拟电路进阶",
        "07_工程实践", "01_概率与随机信号", "02_电磁场与微波",
        "06_嵌入式与计算机", "08_半导体与器件", "09_学术与职业",
    ]
    def keyf(item):
        cat = item[0]
        try:
            return order_pref.index(cat)
        except ValueError:
            return 99

    lines = ["#EXTM3U"]
    for cat, path, bi in sorted(playlist, key=keyf):
        lines.append("#EXTINF:-1,%s / %s" % (cat, path.stem))
        lines.append(str(path))
    m3u.write_text("\n".join(lines), encoding="utf-8")
    print("playlist", m3u, "items", len(playlist))
    print("final mp4", sum(1 for _, p, _ in playlist if p.exists()))


if __name__ == "__main__":
    main()
