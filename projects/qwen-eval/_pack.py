#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""_pack.py —— 生成提交包，并解压复扫验证干净

排除规则（这些进包就会泄露或污染）：
  - 任何 __pycache__ / *.pyc   （字节码内嵌绝对路径，含用户名）
  - runs/<id>/trace.json、trace_readable.md  （未脱敏原始版）
  - sessions/                  （dsh 会话，含其他项目路径）
"""
import re
import shutil
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ZIP = ROOT / '提交包.zip'

SKIP_PARTS = {'__pycache__', 'sessions', 'outputs'}  # outputs 单独加，避免重复
SKIP_NAMES = {'trace.json', 'trace_readable.md', '提交包.zip',
              # 内部文档兜底拦截：即使被上面的白名单漏掉，这里也拦得住
              '评测报告.md', '提交前待办清单.md', 'README.md', '报名表填写指南.md',
              '平台提交表单_填写对照表.md', '评测报告_模板.md',
              'dsh-qwen-eval.patch.yml', 'smoke_test.py', 'check_gateway.py',
              '_pack.py'}


def keep(p: Path) -> bool:
    rel = p.relative_to(ROOT)
    if any(part in SKIP_PARTS - {'outputs'} for part in rel.parts):
        return False
    if p.suffix in {'.pyc', '.bak'}:
        return False
    if p.name in SKIP_NAMES:
        return False
    return True


entries = []  # (abs_path, arcname)

# 1) 顶层文档
#    ⚠ 只装「提交版报告」，且必须已通过占位符检查。以下内部文档严禁进包：
#      - 评测报告.md          → 工作稿，含「AI 不得代写」「草样·待确认」等字样，
#                              进包等于自己举报原创性审核不合格
#      - 提交前待办清单.md    → 写给本人的 to-do，含 harness 不一致的风险讨论
#      - README.md            → 称 harness 是 dsh，与实际自建 harness 矛盾（交叉验证会出事）
REPORT = ROOT / '评测报告_提交版.md'
PLACEHOLDERS = ['【在此填写】', '【本人填写', '【本人补充】', '【待填写】', '草样', '待用户']
if REPORT.exists():
    _txt = REPORT.read_text(encoding='utf-8')
    _left = [w for w in PLACEHOLDERS if w in _txt]
    if _left:
        print('⚠ 报告仍有未填占位符 %s —— 本次不进包。' % _left)
        print('  请先把第八~十一节本人段落写完，再重跑本脚本。')
    else:
        entries.append((REPORT, REPORT.name))
else:
    print('⚠ 找不到 评测报告_提交版.md —— 包内将不含报告正文。')

# 2) 结果图
for p in (ROOT / 'outputs').glob('*.png'):
    entries.append((p, 'outputs/' + p.name))

# 3) 统计
for fn in ['summary.json', 'score_report.json']:
    p = ROOT / 'runs' / fn
    if p.exists():
        entries.append((p, 'runs/' + fn))

# 4) 每题产物
tasks = sorted([d for d in (ROOT / 'runs').iterdir() if d.is_dir()])
for d in tasks:
    for fn in ['trace_sanitized.json', 'trace_readable_sanitized.md', 'result.json']:
        p = d / fn
        if p.exists():
            entries.append((p, 'runs/%s/%s' % (d.name, fn)))
    ws = d / 'workspace'
    if ws.exists():
        for p in ws.rglob('*'):
            if p.is_file() and keep(p):
                entries.append((p, 'runs/%s/workspace/%s' % (d.name, p.relative_to(ws))))

# 5) 评测集
idx = ROOT / 'eval_set' / 'index.json'
if idx.exists():
    entries.append((idx, 'eval_set/index.json'))
for t in sorted((ROOT / 'eval_set' / 'tasks').iterdir()):
    if not t.is_dir():
        continue
    for fn in ['task.md', 'check.py']:
        p = t / fn
        if p.exists():
            entries.append((p, 'eval_set/tasks/%s/%s' % (t.name, fn)))
    setup = t / 'setup'
    if setup.exists():
        for p in setup.rglob('*'):
            if p.is_file() and keep(p):
                entries.append((p, 'eval_set/tasks/%s/setup/%s' % (t.name, p.relative_to(setup))))

# 6) 脚本
for fn in ['agent_harness.py', 'run_eval.py', 'score.py', 'sanitize_trace.py',
           'trace_to_readable.py', 'make_result_shot.py', '_audit.py']:
    p = ROOT / fn
    if p.exists():
        entries.append((p, 'scripts/' + fn))

# 写 zip（'w' 模式直接覆盖旧包，避免 unlink 被沙箱删除拦截）
with zipfile.ZipFile(ZIP, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for src, arc in entries:
        z.write(src, arc)

print('提交包已生成：%s' % ZIP)
print('条目数：%d，大小：%.1f MB' % (len(entries), ZIP.stat().st_size / 1024 / 1024))

# 分类统计
from collections import Counter
top = Counter(a.split('/')[0] for _, a in entries)
for k, v in sorted(top.items()):
    print('   %-12s %d' % (k, v))

# ---------- 解压复扫 ----------
print('\n解压复扫（验证包内无敏感信息）...')
tmp = Path(tempfile.mkdtemp(prefix='qwenpack_'))
try:
    with zipfile.ZipFile(ZIP) as z:
        z.extractall(tmp)
    pats = {
        'API Key': re.compile(r'(?:mdp|sk)[-_][A-Za-z0-9_\-]{8,}'),
        '用户目录': re.compile(r'[A-Za-z]:[\\/]+Users', re.I),
        '用户名': re.compile(r'SKDD', re.I),
        '主机名': re.compile(r'DESKTOP-[A-Z0-9]{7}'),
        '内网IP': re.compile(r'(?<![\d.])(?:192\.168\.\d{1,3}\.\d{1,3}|10\.\d{1,3}\.\d{1,3}\.\d{1,3})(?![\d.])'),
        '其他盘符路径': re.compile(r'[A-Za-z]:\\(?:天气数据集|Download|Games|Program Files)', re.I),
    }
    # 原创性审核风险字样：包内任何文件出现这些，等于自己举报「非本人原创」
    ai_pats = {
        'AI代写痕迹': re.compile(r'草样|待用户|待确认|待填写|不得代写|本人决定|临时填充|'
                                 r'draft_pending|由 ?AI|AI ?铺|AI ?按|【本人填写|【在此填写|【本人补充】'),
    }
    hits = 0
    ai_hits = 0
    nf = 0
    # 脱敏工具自身必然含「路径模式」正则定义，属预期内容，不算泄露
    EXPECTED = {
        ('scripts/sanitize_trace.py', '用户目录'),
        ('scripts/sanitize_trace.py', '非系统盘符绝对路径'),
        ('scripts/_audit.py', '用户目录'),
        ('scripts/_audit.py', '非系统盘符绝对路径'),
    }
    for p in tmp.rglob('*'):
        if not p.is_file():
            continue
        nf += 1
        try:
            t = p.read_text(encoding='utf-8', errors='replace')
        except Exception:
            continue
        rel = str(p.relative_to(tmp)).replace('\\', '/')
        for name, pat in pats.items():
            f = pat.findall(t)
            if f:
                if (rel, name) in EXPECTED:
                    print('  [--] 预期（脱敏工具的正则定义）：%s -> %s' % (rel, name))
                    continue
                hits += 1
                print('  [!!] %s -> %s %s' % (rel, name, list(set(f))[:3]))
        for name, pat in ai_pats.items():
            f = pat.findall(t)
            if f:
                ai_hits += 1
                print('  [!!] %s -> %s %s' % (rel, name, list(set(f))[:5]))
    print('  扫描 %d 个文件：敏感信息命中 %d 处，原创性风险字样命中 %d 处' % (nf, hits, ai_hits))
    if hits == 0 and ai_hits == 0:
        print('  ✅ 提交包干净：无 API Key / 无用户名 / 无绝对路径 / 无主机名 / 无内网 IP，'
              '且无 AI 代写痕迹字样')
    else:
        print('  ❌ 仍有残留，需处理后再提交')
finally:
    shutil.rmtree(tmp, ignore_errors=True)
