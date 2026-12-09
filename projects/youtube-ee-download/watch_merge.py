# -*- coding: utf-8 -*-
"""后台看护：自然片下完自动合并碎片；不主动再搜新片（流量由人工/已有任务控制）。"""
import re
import subprocess
import time
from pathlib import Path

FFMPEG = r"D:\Download\小牛视频翻译GPU版本CUDA129\tools\yt-dlp\ffmpeg.exe"
ROOTS = [
    Path(r"E:\YouTube精选_自然与荒野_20260917"),
    Path(r"E:\YouTube精选_电子信息_进阶_20260917"),
]
LOG = Path(r"E:\YouTube精选_自然与荒野_20260917\看护日志.txt")


def log(m):
    line = time.strftime("%H:%M:%S ") + m
    print(line, flush=True)
    try:
        LOG.write_text(LOG.read_text(encoding="utf-8", errors="ignore") + line + "\n" if LOG.exists() else line + "\n",
                       encoding="utf-8")
    except Exception:
        pass


def merge_fragments(folder: Path):
    # group stem.f###.mp4 + stem.m4a
    groups = {}
    for p in folder.rglob("*"):
        if not p.is_file():
            continue
        m = re.match(r"^(?P<base>.+)\.f\d+(?:-\d+)?\.(?P<ext>mp4|m4a)$", p.name, re.I)
        if m:
            groups.setdefault(str(folder / m.group("base")), {})[m.group("ext").lower()] = p
    for key, parts in groups.items():
        base = Path(key)
        final = base.with_suffix(".mp4")
        if final.exists() and final.stat().st_size > 500000:
            continue
        if "mp4" not in parts:
            continue
        # wait until .part gone
        part = Path(str(parts["mp4"]) + ".part")
        if part.exists() or list(folder.glob(base.name + ".part*")):
            continue
        aud = parts.get("m4a")
        if not aud:
            # maybe complete single file still named f###
            try:
                parts["mp4"].replace(final)
                log("rename " + final.name)
            except Exception as e:
                log("rename fail " + str(e))
            continue
        cmd = [FFMPEG, "-y", "-i", str(parts["mp4"]), "-i", str(aud),
               "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
               "-movflags", "+faststart", str(final)]
        r = subprocess.run(cmd, capture_output=True, timeout=900)
        if final.exists() and final.stat().st_size > 500000:
            log("merged " + final.name)
            try:
                parts["mp4"].unlink(missing_ok=True)
                aud.unlink(missing_ok=True)
            except Exception:
                pass


def folder_gb(p: Path):
    s = 0
    for f in p.rglob("*"):
        if f.is_file():
            try:
                s += f.stat().st_size
            except Exception:
                pass
    return s / 1024**3


def main():
    while True:
        total = 0
        for root in ROOTS:
            if root.exists():
                try:
                    merge_fragments(root)
                except Exception as e:
                    log("merge err %s" % e)
                total += folder_gb(root)
        log("E folders ~%.2f GB (nature+ee)" % total)
        time.sleep(120)


if __name__ == "__main__":
    main()
