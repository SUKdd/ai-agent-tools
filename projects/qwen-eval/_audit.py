#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""_audit.py —— 提交前审计（只读，不改任何产物）

做三件事：
  1) 用 summary.json 重算所有聚合指标，与 score_report.json、评测报告.md 三方比对
  2) 扫描全部脱敏产物，检查是否有 Key / 用户目录 / 用户名 / IP / 主机名 / 邮箱残留
  3) 清点附件齐全性（40 题 × 各产物）
"""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RUNS = ROOT / 'runs'
REPORT = ROOT / '评测报告.md'

problems = []
notes = []


def ok(msg):
    print('  [OK] ' + msg)


def bad(msg):
    problems.append(msg)
    print('  [!!] ' + msg)


def info(msg):
    notes.append(msg)
    print('  [--] ' + msg)


# ---------- 1. 聚合指标重算 ----------
print('=' * 62)
print('1. 聚合指标重算（数据源：runs/summary.json）')
print('=' * 62)

summary = json.loads((RUNS / 'summary.json').read_text(encoding='utf-8'))
score = json.loads((RUNS / 'score_report.json').read_text(encoding='utf-8'))
rows = summary['results']

cats = {}
for r in rows:
    cats.setdefault(r['category'], []).append(r)


def agg(items):
    n = len(items)
    return {
        'n': n,
        'passed': sum(1 for x in items if x['passed']),
        'avg_rounds': sum(x['rounds'] for x in items) / n,
        'avg_tool_calls': sum(x['tool_calls'] for x in items) / n,
        'avg_tokens': sum(x['tokens'] for x in items) / n,
        'avg_elapsed_s': sum(x['elapsed_s'] for x in items) / n,
    }


recalc = {'overall': agg(rows)}
for c, items in cats.items():
    recalc[c] = agg(items)

print('\n类别           题数  通过   平均轮数  平均工具  平均token  平均耗时')
for c in ['bugfix', 'codegen', 'refactor', 'script']:
    a = recalc[c]
    print('%-14s %4d  %4d   %7.2f  %8.2f  %9.0f  %8.1f'
          % (c, a['n'], a['passed'], a['avg_rounds'], a['avg_tool_calls'],
             a['avg_tokens'], a['avg_elapsed_s']))
a = recalc['overall']
print('%-14s %4d  %4d   %7.2f  %8.2f  %9.0f  %8.1f'
      % ('合计', a['n'], a['passed'], a['avg_rounds'], a['avg_tool_calls'],
         a['avg_tokens'], a['avg_elapsed_s']))

print('\n-- 与 score_report.json 逐项比对 --')
for c in ['overall', 'bugfix', 'codegen', 'refactor', 'script']:
    s = score['overall'] if c == 'overall' else score['by_category'][c]
    r = recalc[c]
    checks = [
        ('n', s['n'], r['n'], 0),
        ('passed', s['passed'], r['passed'], 0),
        ('avg_rounds', s['avg_rounds'], r['avg_rounds'], 0.01),
        ('avg_tool_calls', s['avg_tool_calls'], r['avg_tool_calls'], 0.01),
        ('avg_tokens', s['avg_tokens'], r['avg_tokens'], 1.0),
        ('avg_elapsed_s', s['avg_elapsed_s'], r['avg_elapsed_s'], 0.01),
    ]
    for name, sv, rv, tol in checks:
        if abs(sv - rv) > tol:
            bad('score_report[%s].%s = %s，重算 = %s' % (c, name, sv, rv))
    ok('%s 六项指标与 score_report 一致' % c)

# ---------- 2. 与报告 md 的数字比对 ----------
print('\n' + '=' * 62)
print('2. 评测报告.md 中的数字比对')
print('=' * 62)
md = REPORT.read_text(encoding='utf-8')

# 2.1 主表：| bugfix（缺陷修复） | 10 | 10 | 100% | 8.20 | 8.70 | 13421 |
cat_cn = {'bugfix': 'bugfix（缺陷修复）', 'codegen': 'codegen（代码生成）',
          'refactor': 'refactor（跨文件重构）', 'script': 'script（脚本类）'}
for c, label in cat_cn.items():
    m = re.search(r'\|\s*' + re.escape(label) + r'\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)%\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*(\d+)\s*\|', md)
    if not m:
        bad('报告主表找不到类别行：%s' % label)
        continue
    n, p, pr, ar, at, atk = int(m.group(1)), int(m.group(2)), int(m.group(3)), float(m.group(4)), float(m.group(5)), int(m.group(6))
    r = recalc[c]
    if n != r['n'] or p != r['passed']:
        bad('%s 题数/通过数不符：报告 %d/%d，实际 %d/%d' % (label, n, p, r['n'], r['passed']))
    elif abs(ar - r['avg_rounds']) > 0.01 or abs(at - r['avg_tool_calls']) > 0.01 or abs(atk - round(r['avg_tokens'])) > 1:
        bad('%s 均值不符：报告 %.2f/%.2f/%d，实际 %.2f/%.2f/%.0f'
            % (label, ar, at, atk, r['avg_rounds'], r['avg_tool_calls'], r['avg_tokens']))
    else:
        ok('%s 主表数字全部吻合' % label)

# 2.2 合计行
m = re.search(r'\|\s*\*\*合计\*\*\s*\|\s*\*\*(\d+)\*\*\s*\|\s*\*\*(\d+)\*\*\s*\|\s*\*\*(\d+)%\*\*\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*(\d+)\s*\|', md)
if m:
    r = recalc['overall']
    if int(m.group(1)) != r['n'] or int(m.group(2)) != r['passed']:
        bad('合计行不符')
    elif abs(float(m.group(4)) - r['avg_rounds']) > 0.01 or abs(float(m.group(5)) - r['avg_tool_calls']) > 0.01:
        bad('合计均值不符：报告 %s/%s，实际 %.2f/%.2f' % (m.group(4), m.group(5), r['avg_rounds'], r['avg_tool_calls']))
    else:
        ok('合计行吻合（%d/%d，均轮 %s，均工具 %s）' % (r['n'], r['passed'], m.group(4), m.group(5)))
else:
    bad('报告找不到合计行')

# 2.3 单题明细表：逐题核对
by_id = {x['task']: x for x in rows}
detail_ok = 0
for m in re.finditer(r'\|\s*((?:bugfix|codegen|refactor|script)_\d{3})\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*([\d.]+)\s*\|', md):
    tid, rd, tc, tk, el = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4)), float(m.group(5))
    r = by_id.get(tid)
    if not r:
        bad('报告明细表出现未知任务 %s' % tid)
        continue
    if r['rounds'] != rd or r['tool_calls'] != tc or r['tokens'] != tk:
        bad('%s 明细不符：报告 %d/%d/%d，实际 %d/%d/%d'
            % (tid, rd, tc, tk, r['rounds'], r['tool_calls'], r['tokens']))
    else:
        detail_ok += 1
print('\n  [OK] 单题明细表 %d 行全部与 summary.json 吻合' % detail_ok)
if detail_ok != 40:
    bad('单题明细表只核到 %d 行，应为 40 行' % detail_ok)

# 2.4 通过率文字
if '40/40' in md:
    ok('通过率文字 40/40 与实际一致')
else:
    bad('报告未出现 40/40')

# ---------- 3. 脱敏残留扫描 ----------
print('\n' + '=' * 62)
print('3. 脱敏残留扫描（扫全部 *_sanitized.*）')
print('=' * 62)

PATTERNS = [
    ('API Key(mdp-)', re.compile(r'mdp-[A-Za-z0-9_\-]{8,}')),
    ('API Key(sk-)', re.compile(r'sk-[A-Za-z0-9_\-]{8,}')),
    ('用户目录(盘符\\Users)', re.compile(r'[A-Za-z]:[\\/]+Users', re.I)),
    ('主机名 DESKTOP-', re.compile(r'DESKTOP-[A-Z0-9]{7}', re.I)),
    ('手机号', re.compile(r'(?<!\d)1[3-9]\d{9}(?!\d)')),
    ('邮箱', re.compile(r'[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}')),
    # 必须四段齐全，否则会误伤 elapsed_s 这类小数值（如 10.59）
    ('内网IP(192.168/10/172.16-31 四段)', re.compile(
        r'(?<![\d.])(?:'
        r'192\.168\.\d{1,3}\.\d{1,3}'
        r'|10\.\d{1,3}\.\d{1,3}\.\d{1,3}'
        r'|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}'
        r')(?![\d.])')),
    ('非系统盘符绝对路径', re.compile(
        r'(?<![A-Za-z0-9])[A-Za-z]:\\(?!Windows\b|Program Files)'
        r'[^\s"\'<>\\]{2,}', re.I)),
]
# 本机用户名从环境变量读取，源码中不硬编码任何真实用户名
_LOCAL_USER = os.environ.get('USERNAME') or os.environ.get('USER') or ''
if _LOCAL_USER:
    PATTERNS.append(('本机用户名', re.compile(re.escape(_LOCAL_USER), re.I)))

files = sorted(RUNS.glob('*/trace_sanitized.json')) + sorted(RUNS.glob('*/trace_readable_sanitized.md'))
print('  待扫描文件 %d 个' % len(files))
hits_by_file = {}
for f in files:
    t = f.read_text(encoding='utf-8', errors='replace')
    for name, pat in PATTERNS:
        found = pat.findall(t)
        if found:
            hits_by_file.setdefault(str(f.relative_to(ROOT)), []).append((name, list(set(found))[:3]))

if not hits_by_file:
    ok('全部脱敏文件干净：无 Key / 无用户目录 / 无用户名 / 无 IP / 无主机名残留')
else:
    for f, hs in hits_by_file.items():
        for name, sample in hs:
            bad('%s 残留【%s】：%s' % (f, name, sample))

# ---------- 4. 附件齐全性 ----------
print('\n' + '=' * 62)
print('4. 附件齐全性清点')
print('=' * 62)

missing = []
have_ws = 0
for r in rows:
    d = RUNS / r['task']
    for fn in ['trace.json', 'result.json', 'trace_sanitized.json',
               'trace_readable.md', 'trace_readable_sanitized.md']:
        if not (d / fn).exists():
            missing.append('%s/%s' % (r['task'], fn))
    if (d / 'workspace').exists() and any((d / 'workspace').iterdir()):
        have_ws += 1
if missing:
    for x in missing[:10]:
        bad('缺文件：%s' % x)
    bad('共缺 %d 个文件' % len(missing))
else:
    ok('40 题 × 5 个轨迹/结果文件全部存在（200 个文件）')

if have_ws == 40:
    ok('40 题的 workspace/ 产物目录均有内容')
else:
    bad('只有 %d/40 题的 workspace/ 有内容' % have_ws)

for fn in ['summary.json', 'score_report.json']:
    if (RUNS / fn).exists():
        ok('统计文件存在：runs/%s' % fn)
    else:
        bad('缺统计文件：runs/%s' % fn)

# setup 与 check.py 清点
tasks_dir = ROOT / 'eval_set' / 'tasks'
if tasks_dir.exists():
    nt = len([d for d in tasks_dir.iterdir() if d.is_dir()])
    nc = len(list(tasks_dir.glob('*/check.py')))
    nm = len(list(tasks_dir.glob('*/task.md')))
    if nt == nc == nm == 40:
        ok('eval_set/tasks 40 个任务均含 task.md + check.py')
    else:
        bad('eval_set/tasks：目录 %d，check.py %d，task.md %d' % (nt, nc, nm))

# 截图
shots = list(ROOT.glob('**/*.png')) + list(ROOT.glob('**/*.jpg'))
print('\n  [--] 截图数量：%d' % len(shots))
for s in shots[:10]:
    print('       %s' % s.relative_to(ROOT))

# ---------- 5. 缓存与未脱敏文件检查 ----------
print('\n' + '=' * 62)
print('5. 缓存 / 未脱敏文件检查（这些绝不能进提交包）')
print('=' * 62)

pyc = sorted(ROOT.rglob('*.pyc'))
pycache = sorted(p for p in ROOT.rglob('__pycache__') if p.is_dir())
print('  [--] *.pyc 文件 %d 个，__pycache__ 目录 %d 个' % (len(pyc), len(pycache)))
if pyc:
    info('⚠ 存在 %d 个 .pyc 缓存文件 —— Python 字节码内嵌绝对路径（含用户名）；'
         '**打包时必须排除**（_pack.py 已自动处理），勿直接提交 workspace/ 或 setup/'
         % len(pyc))
    for p in pyc:
        print('       %s' % p.relative_to(ROOT))

# 未脱敏原始轨迹是否含用户名
raw_leak = []
for p in list(RUNS.glob('*/trace.json')) + list(RUNS.glob('*/trace_readable.md')):
    t = p.read_text(encoding='utf-8', errors='replace')
    if (_LOCAL_USER and re.search(re.escape(_LOCAL_USER), t, re.I)) \
            or re.search(r'[A-Za-z]:[\\/]+Users', t, re.I):
        raw_leak.append(str(p.relative_to(ROOT)))
if raw_leak:
    info('未脱敏原始文件含用户名/绝对路径：%d 个（**属正常**，但绝不可提交）' % len(raw_leak))
    for x in raw_leak[:6]:
        print('       %s' % x)
    if len(raw_leak) > 6:
        print('       ... 共 %d 个' % len(raw_leak))

# sessions/ 是 dsh 会话，含其他项目路径，不可提交
sess = list((ROOT / 'sessions').rglob('*.jsonl')) if (ROOT / 'sessions').exists() else []
if sess:
    info('sessions/ 下有 %d 个 dsh 会话文件（含其他项目路径），**不可提交**' % len(sess))

# ---------- 汇总 ----------
print('\n' + '=' * 62)
print('审计结论')
print('=' * 62)
if problems:
    print('发现 %d 个问题：' % len(problems))
    for p in problems:
        print('  - ' + p)
    sys.exit(1)
else:
    print('全部通过，无问题。')
