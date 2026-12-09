#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""公众号文章批量抓取 -> 存原文

用法：
    python wx_digest.py fetch  <url> [<url> ...]      抓单篇/多篇
    python wx_digest.py batch  -f links.txt           从文件批量抓（每行一个链接）
    python wx_digest.py links  -f export.csv -o links.txt
                                                      从微信导出的聊天记录里抽链接
    python wx_digest.py list                          看已经抓了哪些

抓取走 DeepSeek tools/fetch 接口（key 从 ~/.workbuddy/mcp.json 里读，不落盘不打印）。
原文落在 raw/，文件名 <日期>_<标题slug>.md，正文是 Markdown。
"""
import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(BASE_DIR, "raw")
INDEX = os.path.join(BASE_DIR, "index.json")
MCP_CFG = os.path.expanduser("~/.workbuddy/mcp.json")

QPS_SLEEP = 0.25
TIMEOUT = 90


# ---------------------------------------------------------------- 配置 / 网络

ENV_FILE = os.path.join(BASE_DIR, ".env")


def load_key():
    """按优先级取 key：环境变量 -> 本目录 .env -> 各 MCP 配置"""
    key = os.environ.get("DEEPSEEK_API_KEY", "").strip()
    if key:
        return key

    if os.path.exists(ENV_FILE):
        with open(ENV_FILE, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith("DEEPSEEK_API_KEY"):
                    return line.split("=", 1)[1].strip().strip("'\"")

    for cfg_path in (MCP_CFG,
                     os.path.expanduser("~/.workbuddy-ai/mcp.json"),
                     os.path.join(BASE_DIR, "..", ".workbuddy", "mcp.json")):
        try:
            with open(cfg_path, encoding="utf-8") as f:
                cfg = json.load(f)
        except Exception:
            continue
        for srv in (cfg.get("mcpServers") or {}).values():
            env = srv.get("env") or {}
            if env.get("DEEPSEEK_API_KEY"):
                return env["DEEPSEEK_API_KEY"].strip()

    raise SystemExit(
        "缺少 DEEPSEEK_API_KEY。任选一种：\n"
        "  1) 在本目录建 .env，写一行：DEEPSEEK_API_KEY=sk-xxxx\n"
        "  2) 设环境变量 DEEPSEEK_API_KEY\n"
        "  key 在 platform.deepseek.com 控制台的 API Keys 页面创建。")


def post(path, payload, key):
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        "https://api.deepseek.com" + path, data=data,
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        raise RuntimeError("HTTP %s: %s" % (e.code, body[:200]))
    except urllib.error.URLError as e:
        raise RuntimeError("网络错误: %s" % e.reason)


# ---------------------------------------------------------------- 工具函数

def load_index():
    try:
        with open(INDEX, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_index(idx):
    with open(INDEX, "w", encoding="utf-8") as f:
        json.dump(idx, f, ensure_ascii=False, indent=1)


def url_fingerprint(url):
    """公众号链接的 biz+mid+idx 唯一标识一篇文章；短链退回整串 hash"""
    q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
    if q.get("mid"):
        return "m%s_%s_%s" % (q.get("__biz", [""])[0], q["mid"][0], q.get("idx", ["1"])[0])
    if urllib.parse.urlparse(url).path.startswith("/s/"):
        return urllib.parse.urlparse(url).path.rstrip("/").split("/")[-1][:32]
    return hashlib.md5(url.encode()).hexdigest()[:16]


def slugify(title, n=28):
    t = re.sub(r"[\\/:*?\"<>|\r\n\t]", " ", title or "")
    t = re.sub(r"\s+", "-", t.strip())
    return (t[:n] or "untitled").strip("-")


def guess_account(md):
    """正文里常有「作者：xxx」「来源：xxx」，尽量捞公众号名"""
    for line in md.splitlines()[:12]:
        m = re.match(r"\s*(?:作者|来源|公众号)\s*[：:]\s*(\S{2,24})", line)
        if m:
            return m.group(1).strip()
    return ""


# ---------------------------------------------------------------- 抓取

def fetch_one(url, key):
    data = post("/v1/tools/fetch", {"url": url}, key)
    title = (data.get("title") or "").strip()
    content = (data.get("content") or "").strip()
    if not content:
        raise RuntimeError("接口没返回正文（可能需要登录或已被删除）")
    return title, content


def save_one(url, title, content):
    fp = url_fingerprint(url)
    day = time.strftime("%Y%m%d")
    name = "%s_%s_%s.md" % (day, slugify(title), fp[:10])
    path = os.path.join(RAW_DIR, name)
    os.makedirs(RAW_DIR, exist_ok=True)
    head = "<!--\nsource: %s\nfetched: %s\n-->\n\n" % (url, time.strftime("%Y-%m-%d %H:%M"))
    with open(path, "w", encoding="utf-8") as f:
        f.write(head + content)
    return path


def cmd_fetch(urls, force=False):
    key = load_key()
    idx = load_index()
    ok = skip = fail = 0
    for i, url in enumerate(urls, 1):
        url = url.strip()
        if not url:
            continue
        fp = url_fingerprint(url)
        if fp in idx and not force:
            print("[%d/%d] 已有，跳过：%s" % (i, len(urls), idx[fp]["title"]))
            skip += 1
            continue
        try:
            title, content = fetch_one(url, key)
            path = save_one(url, title, content)
            idx[fp] = {
                "title": title,
                "account": guess_account(content),
                "url": url,
                "file": os.path.relpath(path, BASE_DIR),
                "fetched": time.strftime("%Y-%m-%d"),
                "chars": len(content),
            }
            save_index(idx)
            print("[%d/%d] OK  %s  (%d 字)  -> %s" % (i, len(urls), title, len(content), os.path.basename(path)))
            ok += 1
        except Exception as e:
            print("[%d/%d] FAIL %s  %s" % (i, len(urls), e, url[:80]))
            fail += 1
        time.sleep(QPS_SLEEP)
    print("\n完成：成功 %d，跳过 %d，失败 %d。原文在 raw/" % (ok, skip, fail))


LINK_RE = re.compile(r"https?://mp\.weixin\.qq\.com/(?:s(?:/|\?)|mp/appmsg/show)[^\s\"'<>\\)\]，。；、]*")


def cmd_links(src, out):
    """从任意文本（CSV/JSON/HTML/纯文本）里抽公众号文章链接，去重保序"""
    with open(src, encoding="utf-8", errors="replace") as f:
        text = f.read()
    text = text.replace("&amp;", "&")
    seen, urls = set(), []
    for u in LINK_RE.findall(text):
        u = u.rstrip(",;)")
        fp = url_fingerprint(u)
        if fp not in seen:
            seen.add(fp)
            urls.append(u)
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(urls) + ("\n" if urls else ""))
    print("抽出 %d 条公众号链接 -> %s" % (len(urls), out))


def read_clipboard():
    """读 Windows 剪贴板纯文本（ctypes，免 pywin32）"""
    import ctypes
    from ctypes import wintypes

    CF_UNICODETEXT = 13
    u, k = ctypes.windll.user32, ctypes.windll.kernel32

    u.OpenClipboard.argtypes = [wintypes.HWND]
    u.OpenClipboard.restype = wintypes.BOOL
    u.IsClipboardFormatAvailable.argtypes = [wintypes.UINT]
    u.IsClipboardFormatAvailable.restype = wintypes.BOOL
    u.GetClipboardData.argtypes = [wintypes.UINT]
    u.GetClipboardData.restype = ctypes.c_void_p
    k.GlobalLock.argtypes = [ctypes.c_void_p]
    k.GlobalLock.restype = ctypes.c_void_p
    k.GlobalUnlock.argtypes = [ctypes.c_void_p]

    for _ in range(5):                      # 剪贴板被别的程序占着时重试
        if u.OpenClipboard(None):
            break
        time.sleep(0.1)
    else:
        return ""
    try:
        if not u.IsClipboardFormatAvailable(CF_UNICODETEXT):
            return ""
        h = u.GetClipboardData(CF_UNICODETEXT)
        if not h:
            return ""
        p = k.GlobalLock(h)
        if not p:
            return ""
        try:
            return ctypes.wstring_at(p)
        finally:
            k.GlobalUnlock(h)
    finally:
        u.CloseClipboard()


def guess_title(text):
    for line in text.splitlines():
        s = line.strip()
        if len(s) >= 6:
            return s[:80]
    return "未命名"


def save_clip(text, min_chars):
    """把剪贴板正文落盘，按内容指纹去重"""
    text = (text or "").strip()
    if len(text) < min_chars:
        return None, "太短（%d 字，低于 %d），跳过" % (len(text), min_chars)

    fp = "c" + hashlib.md5(text.encode("utf-8")).hexdigest()[:12]
    idx = load_index()
    if fp in idx:
        return None, "已存过：%s" % idx[fp]["title"]

    title = guess_title(text)
    day = time.strftime("%Y%m%d")
    os.makedirs(RAW_DIR, exist_ok=True)
    path = os.path.join(RAW_DIR, "%s_%s_%s.md" % (day, slugify(title), fp[:8]))
    with open(path, "w", encoding="utf-8") as f:
        f.write("<!--\nsource: clipboard\nfetched: %s\n-->\n\n%s\n" % (time.strftime("%Y-%m-%d %H:%M"), text))

    idx[fp] = {
        "title": title, "account": guess_account(text), "url": "clipboard",
        "file": os.path.relpath(path, BASE_DIR), "fetched": time.strftime("%Y-%m-%d"),
        "chars": len(text),
    }
    save_index(idx)
    return path, title


def cmd_paste(watch, min_chars):
    if not watch:
        path, msg = save_clip(read_clipboard(), min_chars)
        print(("存入 %s\n标题：%s" % (os.path.basename(path), msg)) if path else msg)
        return

    print("监听剪贴板中。在微信里打开文章，Ctrl+A、Ctrl+C，这里会自动落盘。Ctrl+C 退出。")
    seen = set()
    try:
        while True:
            text = (read_clipboard() or "").strip()
            h = hashlib.md5(text.encode("utf-8")).hexdigest() if text else ""
            if text and h not in seen:
                seen.add(h)
                path, msg = save_clip(text, min_chars)
                stamp = time.strftime("%H:%M:%S")
                print("[%s] %s" % (stamp, ("存入 %s（%s 字）" % (os.path.basename(path), len(text))) if path else msg))
            time.sleep(1.0)
    except KeyboardInterrupt:
        print("\n停止。共处理 %d 次复制。" % len(seen))


def cmd_list():
    idx = load_index()
    if not idx:
        print("还没有抓过文章。")
        return
    for v in sorted(idx.values(), key=lambda x: x["fetched"], reverse=True):
        print("%s  %-18s %s  (%d 字)" % (v["fetched"], v["account"][:18], v["title"][:40], v["chars"]))
    print("\n共 %d 篇" % len(idx))


def main():
    ap = argparse.ArgumentParser(description="公众号文章抓取")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p1 = sub.add_parser("fetch", help="抓单篇/多篇")
    p1.add_argument("urls", nargs="+")
    p1.add_argument("--force", action="store_true", help="已抓过的也重抓")

    p2 = sub.add_parser("batch", help="从文件批量抓")
    p2.add_argument("-f", "--file", required=True)
    p2.add_argument("--force", action="store_true")

    p3 = sub.add_parser("links", help="从导出文件里抽链接")
    p3.add_argument("-f", "--file", required=True)
    p3.add_argument("-o", "--out", default=os.path.join(BASE_DIR, "links.txt"))

    p4 = sub.add_parser("paste", help="把剪贴板里的正文存下来")
    p4.add_argument("--watch", action="store_true", help="持续监听剪贴板")
    p4.add_argument("--min-chars", type=int, default=300, help="少于这么多字视为非正文")

    sub.add_parser("list", help="看抓取清单")

    a = ap.parse_args()
    if a.cmd == "fetch":
        cmd_fetch(a.urls, a.force)
    elif a.cmd == "batch":
        with open(a.file, encoding="utf-8") as f:
            urls = [x.strip() for x in f if x.strip() and not x.startswith("#")]
        cmd_fetch(urls, a.force)
    elif a.cmd == "links":
        cmd_links(a.file, a.out)
    elif a.cmd == "paste":
        cmd_paste(a.watch, a.min_chars)
    elif a.cmd == "list":
        cmd_list()


if __name__ == "__main__":
    main()
