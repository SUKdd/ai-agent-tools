# -*- coding: utf-8 -*-
"""自然探索 / 荒野求生 / 自然旅行 · 尽量 4K 下载"""
import json
import os
import subprocess
import time
from pathlib import Path

YTDLP = r"D:\Download\小牛视频翻译GPU版本CUDA129\tools\py\Scripts\yt-dlp.exe"
FFMPEG = r"D:\Download\小牛视频翻译GPU版本CUDA129\tools\yt-dlp\ffmpeg.exe"
PROXY = "http://127.0.0.1:7897"
OUT = Path(r"E:\YouTube精选_自然与荒野_20260917")
LOG = OUT / "下载日志.txt"
REPORT = OUT / "下载验收.json"

EXISTING = {
    "HZGCoVF3YvM", "2tAMX0wOKKU", "XoVW7CRR5JY", "ks8RQ9CD72Q", "idJEMYhrIfs",
    "M8XaJdii3zY", "9yNQBWKRSs4", "IZJQXlbm2dU", "8e4Sf6rL3zk", "1afrzErFy_k",
    "Vw7pzzdusWA", "JogSnkvENr0", "lSHAE_Y6snc", "MsdJgEinb34", "6rmErwU5E-k",
    "6VSUshhCpYg", "o4_NeqlJgOs", "WVv2jWXW0K4", "y4JM71TeGlY",
    "spUNpyF58BY", "r6sGWTCMz2k", "KuXjwB4LzSA", "j0wJBEZdwLs", "h7apO7q16V0",
    "oI_X2cMHNe0", "sTu3LwpF6XI", "fCbAafKLqC8", "LnzuMJLZRdU", "_Pqfjer8-O4",
    "dX9CGRZwD-w", "1I1vxu5qIUM", "_ZKNOKHpqE4", "UR0hOmjaHp0", "Mbx5IMICS_Y",
    "GK2pZ_oVU1o", "aircAruvnKk", "MBnnXbOM5S4", "fVO7LOhfn0w", "l58uYZi-xjk",
    "wKZYnHKyx7I", "kYhaqsCxltE", "k0zeegbCa38", "5BqqNbjDDTQ", "e4SKXvU4SGE",
    "RgnVjbq5nxg", "R-ciofN3rT8",
    "CRvVDoQJjYI", "ThoA4amCAX4", "hpeKrMG-WP0", "UzW_jAJzlgI", "V_jYXQFjCmA",
    "ozeYaikI11g", "VwnUuBshXGw", "X8jsijhllIA", "Z0Ylnk8zXRo", "2IReMT_zjK8",
    "GtVDTp826DE", "ltRlHzOSOzY",
}

# 自然/荒野/旅行：prefer 4K when available
# (分类, 名称, 搜索词, prefer_4k)
CURATED = [
    ("01_自然纪录片", "草原与野生动物 4K 短片", "grassland wildlife 4k nature short documentary", True),
    ("01_自然纪录片", "海洋珊瑚礁 4K 短片", "ocean coral reef 4k short nature film", True),
    ("01_自然纪录片", "雨林声音与画面 4K", "rainforest 4k nature ambience short", True),
    ("01_自然纪录片", "极地冰川航拍 4K", "arctic glacier aerial 4k nature short", True),
    ("02_荒野求生", "bushcraft 精华片段", "bushcraft skills short wilderness", False),
    ("02_荒野求生", "野外取火特写", "wilderness fire starting bushcraft short", False),
    ("02_荒野求生", "庇护所搭建过程", "wilderness shelter building bushcraft", False),
    ("02_荒野求生", "荒野过夜剪辑", "solo wilderness overnight camping short", False),
    ("03_自然旅行", "国家公园 4K 航拍", "national park aerial 4k scenic short", True),
    ("03_自然旅行", "冰岛风光 4K", "iceland 4k scenic nature short travel", True),
    ("03_自然旅行", "阿尔卑斯山 4K", "swiss alps 4k mountains scenic short", True),
    ("03_自然旅行", "新西兰南岛 4K", "new zealand 4k nature scenic short", True),
    ("03_自然旅行", "无人机地球风光 4K", "cinematic drone earth 4k nature short", True),
    ("03_自然旅行", "日本山野四季短片", "japan mountains seasons 4k nature short", True),
    ("04_露营与户外", "电影感露营 4K 短片", "cinematic camping 4k short outdoor", True),
    ("04_露营与户外", "森林溪流 ASMR 4K", "forest stream 4k asmr nature short", True),
    ("04_露营与户外", "雪山营地短片", "snow mountain camp overnight short", False),
    ("04_露营与户外", "河流皮划艇 4K", "kayak river 4k nature short outdoor", True),
    ("05_观鸟与动物", "鸟类特写 4K", "birds wildlife 4k short nature film", True),
    ("05_观鸟与动物", "非洲动物 4K 短片", "africa safari wildlife 4k short", True),
    ("05_观鸟与动物", "熊猫山林 4K", "panda forest 4k china nature short", True),
    ("05_观鸟与动物", "山间野生动物", "mountain wildlife animals nature short", False),
]


def log(msg):
    line = "[%s] %s" % (time.strftime("%Y-%m-%d %H:%M:%S"), msg)
    print(line, flush=True)
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def run(cmd, timeout=3600):
    env = os.environ.copy()
    env["HTTP_PROXY"] = PROXY
    env["HTTPS_PROXY"] = PROXY
    env["ALL_PROXY"] = PROXY
    env["PYTHONIOENCODING"] = "utf-8"
    return subprocess.run(cmd, capture_output=True, timeout=timeout, env=env,
                          text=True, encoding="utf-8", errors="replace")


def search(query, n=10):
    cmd = [YTDLP, "--proxy", PROXY, "--no-update",
           "--js-runtimes", r"node:C:\Program Files\nodejs",
           "--remote-components", "ejs:github",
           "--flat-playlist", "--dump-json",
           "--playlist-end", str(n), "ytsearch%s:%s" % (n, query)]
    r = run(cmd, timeout=180)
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
        title = (j.get("title") or "") + ""
        tl = title.lower()
        # 标题明确是整集/长片则跳过，控流量
        if any(k in tl for k in ("full episode", "full movie", "complete documentary")):
            continue
        if dur and (dur < 200 or dur > 1800):
            continue
        items.append({
            "id": vid,
            "title": title,
            "duration": dur,
            "url": "https://www.youtube.com/watch?v=%s" % vid,
            "title4k": ("4k" in tl or "uhd" in tl or "2160" in title),
        })
    return items


def safe_name(s):
    for ch in '\\/:*?"<>|':
        s = s.replace(ch, "_")
    return s.strip()[:40]


def download(url, outtmpl, prefer_4k=True):
    if prefer_4k:
        fmt = ("bestvideo[height<=2160][ext=mp4]+bestaudio[ext=m4a]/"
               "bestvideo[height<=1440]+bestaudio/"
               "bestvideo[height<=1080]+bestaudio/best[height<=2160]/best")
    else:
        fmt = ("bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/"
               "best[height<=1080]/best")
    cmd = [YTDLP, "--proxy", PROXY, "--no-update",
           "--js-runtimes", r"node:C:\Program Files\nodejs",
           "--remote-components", "ejs:github",
           "-f", fmt,
           "--merge-output-format", "mp4",
           "--retries", "6", "--fragment-retries", "6",
           "--sleep-requests", "1.0", "--sleep-interval", "1.5",
           "--max-sleep-interval", "6",
           "--newline", "--no-playlist", "--ffmpeg-location", FFMPEG,
           "-o", outtmpl, url]
    r = run(cmd, timeout=7200)
    return r.returncode, (r.stderr or "")


def download_subs(url, outtmpl):
    cmd = [YTDLP, "--proxy", PROXY, "--no-update", "--skip-download",
           "--write-subs", "--write-auto-subs",
           "--sub-langs", "en,zh-Hans,zh-CN,zh",
           "--sub-format", "srt/best",
           "--sleep-requests", "2", "--retries", "4",
           "--no-playlist", "-o", outtmpl, url]
    r = run(cmd, timeout=400)
    return r.returncode


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    log("nature batch out=%s" % OUT)
    results = []
    seen = set(EXISTING)
    idx = 0
    for category, cname, query, prefer_4k in CURATED:
        log("=== %s | %s | %s | 4k=%s" % (category, cname, query, prefer_4k))
        try:
            cands = search(query, n=12)
        except Exception as e:
            log("search fail %s" % e)
            cands = []
        if not cands:
            results.append({"category": category, "name": cname, "status": "empty"})
            continue
        # prefer titles containing 4k/uhd if requested
        ordered = cands
        if prefer_4k:
            ordered = sorted(cands, key=lambda x: (not x.get("title4k"), x.get("duration") or 0), reverse=True)
        picked = None
        for c in ordered:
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
        log("  pick: %s | %s | %ss" % (picked["id"], picked["title"][:80], picked.get("duration")))
        rc_v, err = download(url, outtmpl, prefer_4k=prefer_4k)
        log("  video rc=%s" % rc_v)
        if rc_v != 0:
            for t in (err or "").splitlines()[-4:]:
                log("  " + t[:220])
            # retry 1080p
            log("  retry 1080p")
            time.sleep(8)
            rc_v, err = download(url, outtmpl, prefer_4k=False)
            log("  retry rc=%s" % rc_v)
        rc_s = download_subs(url, outtmpl)
        final = folder / (stem + ".mp4")
        # merge fragments
        vids = list(folder.glob(stem + ".f*.mp4"))
        auds = list(folder.glob(stem + ".m4a")) + list(folder.glob(stem + ".f*.m4a"))
        if vids and auds and (not final.exists() or final.stat().st_size < 500000):
            try:
                subprocess.run([FFMPEG, "-y", "-i", str(vids[0]), "-i", str(auds[0]),
                                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                                "-movflags", "+faststart", str(final)],
                               capture_output=True, timeout=900)
            except Exception as e:
                log("  merge fail %s" % e)
        ok = final.exists() and final.stat().st_size > 200000
        results.append({
            "category": category,
            "name": cname,
            "video_id": picked["id"],
            "title": picked["title"],
            "url": url,
            "duration": picked.get("duration"),
            "prefer_4k": prefer_4k,
            "video_rc": rc_v,
            "sub_rc": rc_s,
            "status": "ok" if ok else "fail",
            "files": [str(p) for p in folder.glob(stem + "*") if p.suffix in (".mp4", ".srt", ".m4a")],
        })
        EXISTING.add(picked["id"])
        time.sleep(6)

    REPORT.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    ok = sum(1 for r in results if r.get("status") == "ok")
    log("nature done ok=%s/%s" % (ok, len(results)))


if __name__ == "__main__":
    main()
