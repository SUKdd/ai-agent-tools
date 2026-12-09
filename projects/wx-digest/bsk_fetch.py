# -*- coding: utf-8 -*-
"""用 bsk 驱动本机 Edge 批量抓公众号正文。

为什么能成：mp.weixin.qq.com 的验证页（wappoc_appmsgcaptcha）是逐请求挑战，
但只要在同一个浏览器会话里**先访问过一次公众号首页**，拿到 poc 相关 cookie，
后续文章就能正常渲染。nginx 直连（urllib）和伪装 UA 都不行，必须真浏览器。

用法：
    python bsk_fetch.py --in E:\\wx_export\\export\\tech_articles.jsonl --out E:\\wx_export\\export\\full
    python bsk_fetch.py --in ... --limit 20 --sleep 1.5

输入：jsonl，每行至少含 url（t/title/account 可选，会一起带过去）
输出：<out>.jsonl，每行 {t,title,account,url,body,chars,fetched}
     已抓过的 url 跳过，可重复运行续抓。
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BSK = os.path.expanduser(r"~/.local/bin/bsk.exe")
JS = r"""(()=>{
  const g=s=>{const e=document.querySelector(s);return e?e.innerText.trim():''};
  const c=document.querySelector('#js_content');
  const body=c?c.innerText.trim():'';
  return JSON.stringify({title:g('#activity-name'),account:g('#js_name'),
    date:g('#publish_time'),len:body.length,
    cap:location.pathname.indexOf('captcha')>=0,
    err:g('.weui-msg__title'),body});
})()"""


def run(*args, timeout=60):
    p = subprocess.run([BSK, *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=timeout)
    return (p.stdout or "") + (p.stderr or "")


def start_session():
    out = run("session", "start", "--json", "--quiet")
    m = re.search(r'"([a-z]{4})"', out)
    for pat in (r'"session_id"\s*:\s*"([^"]+)"', r'"id"\s*:\s*"([^"]+)"', r'"sid"\s*:\s*"([^"]+)"'):
        m = re.search(pat, out)
        if m:
            return m.group(1)
    if m:
        return m.group(1)
    raise RuntimeError("拿不到 session id：\n" + out[:400])


def warm(sid):
    """访问首页建 cookie，任何一次导航失败的兜底都靠它。"""
    run("navigate", "--session", sid, "https://mp.weixin.qq.com/", timeout=90)


def grab(sid, url):
    nav = run("navigate", "--session", sid, url, timeout=90)
    out = run("evaluate", "--session", sid, JS, timeout=90)
    m = re.search(r"\{.*\}\s*$", out, re.S)
    if not m:
        return None, "evaluate 无输出: " + out[:160]
    try:
        return json.loads(m.group(0)), ""
    except Exception as e:
        return None, "解析失败 %s: %s" % (e, out[:160])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out", dest="out", required=True)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--sleep", type=float, default=1.5)
    ap.add_argument("--newest", action="store_true", help="从最后一条往前抓")
    args = ap.parse_args()

    items = [json.loads(l) for l in open(args.inp, encoding="utf-8") if l.strip()]
    items = [x for x in items if x.get("url")]
    if args.newest:
        items = items[::-1]
    if args.limit:
        items = items[:args.limit]

    done = set()
    if os.path.exists(args.out):
        for l in open(args.out, encoding="utf-8"):
            try:
                done.add(json.loads(l)["url"])
            except Exception:
                pass
    todo = [x for x in items if x["url"] not in done]
    # 没有 chksm 的链接必然跳验证页（实测 100% 相关），直接跳过不浪费时间
    need, skip = [], []
    for x in todo:
        (need if "chksm=" in x["url"] else skip).append(x)
    print("待抓 %d / 共 %d（已抓过 %d，无 chksm 跳过 %d）"
          % (len(need), len(items), len(items) - len(todo), len(skip)), flush=True)
    todo = need

    sid = start_session()
    print("会话", sid, flush=True)
    warm(sid)
    ok = fail = 0
    try:
        with open(args.out, "a", encoding="utf-8") as f:
            for i, x in enumerate(todo, 1):
                res, err = None, ""
                for attempt in range(3):
                    res, err = grab(sid, x["url"])
                    # 只有验证页才重试。正文短不等于失败——活动帖本来就只有百来字，
                    # 拿长度当失败判据会让整批停在原地（踩过：一篇卡两分钟）
                    if res and not res.get("cap"):
                        break
                    warm(sid)
                    time.sleep(6 * (attempt + 1))
                if not res or res.get("cap") or res.get("len", 0) < 20:
                    fail += 1
                    why = err or ("验证页" if (res or {}).get("cap") else
                                  (res or {}).get("err") or "正文太短")
                    print("[%d/%d] FAIL %s | %s" % (i, len(todo), why, x.get("title", "")[:40]), flush=True)
                else:
                    rec = {"t": x.get("t", ""), "title": res["title"] or x.get("title", ""),
                           "account": res["account"] or x.get("account", ""),
                           "date": res["date"], "url": x["url"],
                           "body": res["body"], "chars": res["len"],
                           "fetched": time.strftime("%Y-%m-%d %H:%M")}
                    f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    f.flush()
                    ok += 1
                    print("[%d/%d] OK %4d字 %s | %s" % (i, len(todo), res["len"],
                          rec["account"][:12], rec["title"][:44]), flush=True)
                time.sleep(args.sleep)
    finally:
        run("session", "stop", sid, timeout=30)
    print("完成：成功 %d，失败 %d -> %s" % (ok, fail, args.out), flush=True)


if __name__ == "__main__":
    main()
