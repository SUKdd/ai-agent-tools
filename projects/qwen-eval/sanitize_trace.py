#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
轨迹脱敏：把 trace.json 里的个人信息替换掉，产出可直接提交的版本。

深度评测要求「执行过程数据」，官方审核维度写的是「提供脱敏轨迹/工具事件/执行日志中至少一种」，
所以提交前务必脱敏：用户名、真实路径、手机号、邮箱、公司/学校名、API Key 等。

用法：
  python sanitize_trace.py --in ./runs/run1/trace.json --out ./runs/run1/trace_sanitized.json
  python sanitize_trace.py --in ./runs/run1/trace.json --extra my_rules.txt   # 每行一条：原文=替换

同时会生成 *_readable.md 的可读版脱敏文件。
"""
import argparse
import json
import re
from pathlib import Path

DEFAULT_RULES = [
    (r'mdp-[A-Za-z0-9_\-]{8,}', '<API_KEY>'),
    (r'sk-[A-Za-z0-9_\-]{8,}', '<API_KEY>'),
    # 模型输出的路径有时是双反斜杠转义（C:\\Users\\...），有时含空格，
    # 所以先放一条「通吃」规则：从盘符起、一直吃到引号/换行/尖括号为止。
    (r'[A-Za-z]:[\\/]+Users[\\/]+[^"\'\r\n<>]+', r'<USER_DIR>'),
    (r'[A-Za-z]:\\\\Users\\\\[^\\\\\s"\'<>]+', r'<USER_DIR>'),
    (r'[A-Za-z]:\\Users\\[^\\\s"\'<>]+', r'<USER_DIR>'),
    (r'/Users/[^\s"\'<>/]+', '<USER_DIR>'),
    (r'/home/[^\s"\'<>/]+', '<USER_DIR>'),
    (r'1[3-9]\d{9}', '<PHONE>'),
    (r'[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}', '<EMAIL>'),
    (r'(?i)\b(?:wxid_|qq)\w+', '<ACCOUNT>'),
    (r'DESKTOP-[A-Z0-9]{7}', '<HOSTNAME>'),
    (r'\b(?:\d{1,3}\.){3}\d{1,3}\b', '<IP>'),
]


def build_rules(extra_file=None):
    rules = [(re.compile(p), r) for p, r in DEFAULT_RULES]
    if extra_file:
        for line in Path(extra_file).read_text(encoding='utf-8').splitlines():
            line = line.strip()
            if not line or line.startswith('#') or '=' not in line:
                continue
            a, b = line.split('=', 1)
            rules.append((re.compile(re.escape(a.strip())), b.strip()))
    return rules


def scrub(text, rules):
    hits = 0
    for pat, rep in rules:
        text, n = pat.subn(rep, text)
        hits += n
    return text, hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--in', dest='src', required=True, help='输入 trace.json')
    ap.add_argument('--out', dest='dst', default=None, help='输出脱敏 json')
    ap.add_argument('--extra', default=None, help='额外脱敏规则文件（原文=替换，每行一条）')
    args = ap.parse_args()

    src = Path(args.src)
    dst = Path(args.dst) if args.dst else src.with_name(src.stem + '_sanitized.json')
    rules = build_rules(args.extra)

    raw = src.read_text(encoding='utf-8')
    cleaned, hits = scrub(raw, rules)
    dst.write_text(cleaned, encoding='utf-8')
    print('脱敏完成：%s' % dst)
    print('替换命中 %d 处（规则 %d 条）' % (hits, len(rules)))

    # 可读版
    md_src = src.with_name('trace_readable.md')
    if md_src.exists():
        md_dst = dst.with_name('trace_readable_sanitized.md')
        text, n2 = scrub(md_src.read_text(encoding='utf-8'), rules)
        md_dst.write_text(text, encoding='utf-8')
        print('可读版：%s（命中 %d 处）' % (md_dst, n2))

    # 自检：看还有没有漏网的绝对路径（含双反斜杠转义与正斜杠写法）
    leftovers = set(re.findall(r'[A-Za-z]:[\\/]+Users', cleaned))
    leftovers |= set(re.findall(r'[A-Za-z]:[\\/]{1,}[^\s"\'<>]{0,40}', cleaned))
    if leftovers:
        print('[!] 仍有疑似未脱敏路径，请检查：%s' % list(leftovers)[:5])
    else:
        print('自检通过：未发现残留的用户目录路径')


if __name__ == '__main__':
    main()
