# -*- coding: utf-8 -*-
"""额度用尽守护：主队列跑完就自动加下一组，直到下载反复失败。"""
import os
import subprocess
import time
from pathlib import Path

PY = r"C:\Users\SKDD.I5-14600KF-SKDD\AppData\Local\Programs\Python\Python38\python.exe"
DIR = Path(r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\youtube_ee_download")
LOG = Path(r"E:\下载守护日志.txt")

# 优先顺序：高数 → 认知深化 → 认知扩容 → 自然补充
QUEUES = [
    r"download_math_pack.py",
    r"download_deep_expand.py",
    r"download_expand2.py",
    r"download_theme_expand.py",
    r"download_cognition.py",
    r"download_philosophy.py",
    r"download_nature.py",
]


def log(m):
    line = "[%s] %s" % (time.strftime("%H:%M:%S"), m)
    print(line, flush=True)
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def ytdlp_alive():
    try:
        r = subprocess.run(["tasklist", "/FI", "IMAGENAME eq yt-dlp.exe"],
                           capture_output=True, text=True, timeout=20)
        return "yt-dlp" in (r.stdout or "")
    except Exception:
        return False


def run_script(script):
    env = os.environ.copy()
    env["HTTP_PROXY"] = "http://127.0.0.1:7897"
    env["HTTPS_PROXY"] = "http://127.0.0.1:7897"
    env["ALL_PROXY"] = "http://127.0.0.1:7897"
    env["PYTHONIOENCODING"] = "utf-8"
    path = DIR / script
    log("start %s" % script)
    try:
        r = subprocess.run([PY, str(path)], cwd=str(DIR), env=env,
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=6 * 3600)
        log("%s rc=%s" % (script, r.returncode))
        tail = (r.stdout or "").splitlines()[-3:]
        for t in tail:
            log("  " + t[:160])
        return r.returncode
    except Exception as e:
        log("%s err %s" % (script, e))
        return -1


def e_size():
    s = 0
    for p in Path("E:/").glob("YouTube精选_*"):
        if p.is_dir():
            for f in p.rglob("*"):
                if f.is_file():
                    try:
                        s += f.stat().st_size
                    except Exception:
                        pass
    return s / 1024**3


def main():
    log("quota keeper start, E~%.1fGB" % e_size())
    fail_streak = 0
    round_i = 0
    while fail_streak < 3:
        round_i += 1
        log("=== round %d E~%.1fGB ===" % (round_i, e_size()))
        any_ok = False
        for script in QUEUES:
            # 若已有 yt-dlp 在跑，等一下
            waited = 0
            while ytdlp_alive() and waited < 30:
                time.sleep(20)
                waited += 20
            rc = run_script(script)
            if rc == 0:
                any_ok = True
                fail_streak = 0
            else:
                fail_streak += 1
                log("fail_streak=%d" % fail_streak)
            if fail_streak >= 3:
                break
            time.sleep(3)
        if not any_ok:
            fail_streak += 1
        # 再扫一遍：若 E 还在涨就继续
        log("round end E~%.1fGB" % e_size())
        time.sleep(5)
    log("quota likely exhausted or too many failures. E~%.1fGB" % e_size())


if __name__ == "__main__":
    main()
