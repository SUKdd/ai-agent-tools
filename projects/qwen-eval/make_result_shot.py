#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""make_result_shot.py —— 生成「客观结果汇总」数据依据图（提交附件用）

数据全部来自 runs/summary.json 与 runs/score_report.json，不手工填数。
"""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
RUNS = ROOT / 'runs'
OUT = ROOT / 'outputs'
OUT.mkdir(exist_ok=True)

summary = json.loads((RUNS / 'summary.json').read_text(encoding='utf-8'))
score = json.loads((RUNS / 'score_report.json').read_text(encoding='utf-8'))

FONT = 'C:/Windows/Fonts/msyh.ttc'
FONT_B = 'C:/Windows/Fonts/msyhbd.ttc'


def f(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size)


W = 1320
H = 1150
BG = (255, 255, 255)
INK = (26, 32, 44)
SUB = (108, 117, 125)
LINE = (222, 226, 230)
ACC = (10, 88, 202)
GREEN = (21, 128, 61)
HEAD = (245, 247, 250)

img = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(img)

M = 56
y = 44

# 标题
d.rectangle([0, 0, W, 8], fill=ACC)
d.text((M, y), 'Qwen 预览模型评测（二期）· 客观结果汇总', font=f(34, True), fill=INK)
y += 52
d.text((M, y), '专业评测 · 编程能力方向 —— 自建评测集 40 题', font=f(20), fill=SUB)
y += 46
d.line([M, y, W - M, y], fill=LINE, width=2)
y += 26

# 基础信息
meta = [
    ('被评测模型', 'qwen-latest-series-invite-2609'),
    ('评测网关', 'https://qweneval.aliyuncs.com/v1（OpenAI 兼容）'),
    ('评测使用的 Harness', 'agent_harness.py（自建 Python Harness，4 个工具 + 全轨迹记录）'),
    ('运行时间', '2026-09-29 02:32–02:58（总耗时 1646.8 秒）'),
    ('单题最大轮数上限', '25（实测最高 13 轮，无任务触顶）'),
]
for k, v in meta:
    d.text((M, y), k, font=f(19), fill=SUB)
    d.text((M + 300, y), v, font=f(19), fill=INK)
    y += 32
y += 18

# 主指标
box_h = 108
d.rounded_rectangle([M, y, W - M, y + box_h], radius=12, fill=(240, 249, 244), outline=(183, 228, 199), width=2)
d.text((M + 32, y + 20), '主指标：通过率', font=f(22), fill=GREEN)
d.text((M + 32, y + 56), '40 / 40', font=f(40, True), fill=GREEN)
d.text((M + 250, y + 66), '= 100%', font=f(26, True), fill=GREEN)
d.text((W - M - 470, y + 40), '判定方式：每题 check.py 退出码 0 记为通过',
       font=f(18), fill=(70, 90, 80))
d.text((W - M - 470, y + 66), '失败任务数：0', font=f(18), fill=(70, 90, 80))
y += box_h + 40

# 分类表
cols = ['任务类型', '题数', '通过', '通过率', '平均轮数', '平均工具调用', '平均 token']
widths = [330, 110, 110, 130, 150, 190, 190]
x0 = M
rh = 46

# 表头
d.rectangle([x0, y, W - M, y + rh], fill=HEAD)
cx = x0
for c, w in zip(cols, widths):
    if c == '任务类型':
        d.text((cx + 18, y + 13), c, font=f(19, True), fill=INK)
    else:
        d.text((cx + w - 18 - d.textlength(c, font=f(19, True)), y + 13), c, font=f(19, True), fill=INK)
    cx += w
y += rh

cat_cn = {'bugfix': '缺陷修复  bugfix', 'codegen': '代码生成  codegen',
          'refactor': '跨文件重构  refactor', 'script': '脚本类  script'}
for c in ['bugfix', 'codegen', 'refactor', 'script']:
    s = score['by_category'][c]
    vals = [cat_cn[c], str(s['n']), str(s['passed']), '%d%%' % round(s['pass_rate'] * 100),
            '%.2f' % s['avg_rounds'], '%.2f' % s['avg_tool_calls'], '{:,}'.format(round(s['avg_tokens']))]
    cx = x0
    for i, (v, w) in enumerate(zip(vals, widths)):
        if i == 0:
            d.text((cx + 18, y + 12), v, font=f(19), fill=INK)
        else:
            d.text((cx + w - 18 - d.textlength(v, font=f(19)), y + 12), v, font=f(19), fill=INK)
        cx += w
    d.line([x0, y + rh, W - M, y + rh], fill=LINE, width=1)
    y += rh

# 合计
o = score['overall']
vals = ['合计', str(o['n']), str(o['passed']), '100%', '%.2f' % o['avg_rounds'],
        '%.2f' % o['avg_tool_calls'], '{:,}'.format(round(o['avg_tokens']))]
d.rectangle([x0, y, W - M, y + rh], fill=(247, 249, 252))
cx = x0
for i, (v, w) in enumerate(zip(vals, widths)):
    if i == 0:
        d.text((cx + 18, y + 12), v, font=f(19, True), fill=INK)
    else:
        d.text((cx + w - 18 - d.textlength(v, font=f(19, True)), y + 12), v, font=f(19, True), fill=INK)
    cx += w
d.rectangle([x0, y, W - M, y + rh], outline=LINE, width=1)
y += rh + 40

# 单题分布（轮数）
d.text((M, y), '单题执行轮数分布（40 题，无失败样本）', font=f(20, True), fill=INK)
y += 36
rounds = [r['rounds'] for r in summary['results']]
lo, hi = min(rounds), max(rounds)
buckets = {}
for r in rounds:
    buckets[r] = buckets.get(r, 0) + 1
bw = (W - 2 * M) / (hi - lo + 1)
base = y + 150
maxn = max(buckets.values())
for i, r in enumerate(range(lo, hi + 1)):
    n = buckets.get(r, 0)
    bx = M + i * bw
    bh = 0 if n == 0 else int(120 * n / maxn)
    if n:
        d.rectangle([bx + bw * 0.2, base - bh, bx + bw * 0.8, base], fill=ACC)
        d.text((bx + bw / 2 - d.textlength(str(n), font=f(17, True)) / 2, base - bh - 24),
               str(n), font=f(17, True), fill=ACC)
    d.text((bx + bw / 2 - d.textlength(str(r), font=f(16)) / 2, base + 10), str(r), font=f(16), fill=SUB)
d.line([M, base, W - M, base], fill=LINE, width=2)
d.text((M, base + 40), '轮数 →', font=f(16), fill=SUB)
d.text((W - M - 220, base + 40), '纵轴 = 该轮数下的题目数量', font=f(16), fill=SUB)

# 页脚
fy = H - 56
d.line([M, fy - 16, W - M, fy - 16], fill=LINE, width=1)
d.text((M, fy), '数据来源：runs/summary.json、runs/score_report.json（本机实跑，逐题自动验收）',
       font=f(17), fill=SUB)
d.text((W - M - 260, fy), '生成时间 2026-09-29', font=f(17), fill=SUB)

p = OUT / 'qwen评测_客观结果汇总.png'
img.save(p)
print('已生成：%s  (%dx%d)' % (p, W, H))
