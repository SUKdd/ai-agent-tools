# -*- coding: utf-8 -*-
"""把 full.jsonl 压成一份给模型读的 brief：每篇只留标题 + 前 N 字正文。

用法：
    python make_brief.py --in E:\\wx_export\\export\\full.jsonl --out E:\\wx_export\\export\\brief.md
"""
import argparse
import json
from collections import Counter


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out", dest="out", required=True)
    ap.add_argument("--head", type=int, default=320, help="正文截断字数")
    args = ap.parse_args()

    arts = [json.loads(l) for l in open(args.inp, encoding="utf-8") if l.strip()]
    arts.sort(key=lambda a: a.get("t") or a.get("date") or "")

    lines = ["# 读本（%d 篇）" % len(arts), "",
             "> 每篇：日期 · 公众号 · 标题 · 正文前 %d 字" % args.head, ""]
    for a in arts:
        body = (a.get("body") or "").replace("\n", " ").strip()
        lines.append("## %s　%s" % (a.get("t") or a.get("date") or "?", a.get("title", "")))
        lines.append("- 公众号：%s" % (a.get("account") or "—"))
        lines.append("- 正文：%s…" % body[:args.head])
        lines.append("")

    acct = Counter(a.get("account") or "—" for a in arts)
    head = ["来源分布：" + "、".join("%s(%d)" % (k, v) for k, v in acct.most_common(15)), "",
            "正文长度：中位 %d 字，最长 %d 字，最短 %d 字" % (
                sorted(len(a.get("body") or "") for a in arts)[len(arts) // 2],
                max(len(a.get("body") or "") for a in arts),
                min(len(a.get("body") or "") for a in arts)), ""]
    open(args.out, "w", encoding="utf-8").write("\n".join(lines[:4] + head + lines[4:]))
    print("写出 %s（%d 篇）" % (args.out, len(arts)))


if __name__ == "__main__":
    main()
