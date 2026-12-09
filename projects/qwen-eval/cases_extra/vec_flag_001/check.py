# -*- coding: utf-8 -*-
"""验收脚本：线稿矢量化 + 上色样张。

用法：python check.py <workspace>
exit 0 = 全部核心项通过。

设计说明
--------
「1:1 复刻」不做人工目测，改为**可量化的形状一致度**：
把模型产出的 SVG 渲染成位图，与原始线稿各自取墨迹掩膜，裁到各自外接框后
归一化到同一尺寸，**先做形态学膨胀再算 IoU**。
先膨胀是为了让判定聚焦"形状与位置是否对得上"，而不是被"线条粗细"
（题目本就要求画细）干扰。

核心项（全部通过才 exit 0）：
  1. 产出矢量文件（SVG 或 PDF）
  2. SVG 可解析且含足量路径数据（排除空壳/占位）
  3. 页面为 A4 竖版
  4. 线条为灰色（非纯黑）
  5. 旗面下方存在一道水平横线
  6. 产出上色 PNG，且确实上了色（非灰度）
  7. 形状一致度 IoU ≥ 0.60
"""
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

import cv2
import fitz
import numpy as np
from PIL import Image

WS = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
TASK_DIR = Path(__file__).resolve().parent
ORIGINAL = TASK_DIR / "setup" / "flag_lineart.png"
INKSCAPE = r"C:\Program Files\Inkscape\bin\inkscape.exe"

A4_W_MM, A4_H_MM = 210.0, 297.0
A4_RATIO = A4_W_MM / A4_H_MM          # 0.7071
A4_W_PT, A4_H_PT = 595.28, 841.89

CORE = []          # (名称, 是否通过, 说明)
ADVISORY = []


def add(name, ok, note, core=True):
    (CORE if core else ADVISORY).append((name, bool(ok), note))


def find_files(*suffixes):
    out = []
    for p in WS.rglob("*"):
        if p.is_file() and p.suffix.lower() in suffixes:
            if p.name.lower() == "flag_lineart.png":       # 输入图不算产出
                continue
            out.append(p)
    return sorted(out, key=lambda x: (len(x.parts), x.name))


# ---------- 1. 找产出文件 ----------
svgs = find_files(".svg")
pdfs = find_files(".pdf")
pngs = find_files(".png")
svg = svgs[0] if svgs else None
pdf = pdfs[0] if pdfs else None

add("产出矢量文件", bool(svg or pdf),
    "SVG=%s PDF=%s" % (svg.name if svg else "无", pdf.name if pdf else "无"))

if not (svg or pdf):
    print("没有产出任何矢量文件，后续检查无法进行。")
    for n, ok, note in CORE:
        print("  [%s] %s —— %s" % ("OK" if ok else "!!", n, note))
    sys.exit(1)

# ---------- 2. SVG 解析与路径量 ----------
path_data_len = 0
svg_root = None
if svg:
    try:
        tree = ET.parse(svg)
        svg_root = tree.getroot()
        d_all = []
        for el in svg_root.iter():
            tag = el.tag.split("}")[-1]
            if tag in ("path", "polyline", "polygon", "line", "rect", "circle", "ellipse"):
                d_all.append(el.get("d") or "")
                for k in ("points", "x1", "y1", "x2", "y2", "width", "height", "r"):
                    if el.get(k):
                        d_all.append(el.get(k))
        path_data_len = sum(len(x) for x in d_all)
        n_path = len([e for e in svg_root.iter()
                      if e.tag.split("}")[-1] == "path"])
        add("SVG 可解析且含足量路径", path_data_len > 2000,
            "%d 个 <path>，几何数据共 %d 字符" % (n_path, path_data_len))
    except Exception as e:                                      # noqa: BLE001
        add("SVG 可解析且含足量路径", False, "解析失败：%s: %s" % (type(e).__name__, e))
else:
    add("SVG 可解析且含足量路径", False, "未产出 SVG")

# ---------- 3. A4 页面 ----------
a4_note, a4_ok = "", False
if svg_root is not None:
    w = (svg_root.get("width") or "").strip()
    h = (svg_root.get("height") or "").strip()
    vb = (svg_root.get("viewBox") or "").strip()

    def to_mm(v):
        m = re.match(r"^([\d.]+)\s*(mm|cm|in|pt|px)?$", v)
        if not m:
            return None
        val, unit = float(m.group(1)), (m.group(2) or "px")
        return {"mm": val, "cm": val * 10, "in": val * 25.4,
                "pt": val * 25.4 / 72, "px": val * 25.4 / 96}[unit]

    wmm, hmm = to_mm(w) if w else None, to_mm(h) if h else None
    if wmm and hmm:
        a4_ok = abs(wmm - A4_W_MM) < 3 and abs(hmm - A4_H_MM) < 3
        a4_note = "width=%s height=%s ⇒ %.1f×%.1f mm" % (w, h, wmm, hmm)
    elif vb:
        parts = re.split(r"[\s,]+", vb)
        try:
            vw, vh = float(parts[2]), float(parts[3])
            ratio = vw / vh
            a4_ok = abs(ratio - A4_RATIO) < 0.02
            a4_note = "viewBox=%s ⇒ 宽高比 %.4f（A4 应为 %.4f）" % (vb, ratio, A4_RATIO)
        except Exception:                                       # noqa: BLE001
            a4_note = "viewBox 无法解析：%s" % vb
    else:
        a4_note = "既无 width/height 也无 viewBox"
elif pdf:
    a4_note = "仅有 PDF，改查 PDF 页面尺寸"
else:
    a4_note = "无矢量文件"

if not a4_ok and pdf:
    try:
        doc = fitz.open(str(pdf))
        r = doc[0].rect
        ok_w = abs(r.width - A4_W_PT) < 6
        ok_h = abs(r.height - A4_H_PT) < 6
        ok_landscape = abs(r.width - A4_H_PT) < 6 and abs(r.height - A4_W_PT) < 6
        a4_ok = (ok_w and ok_h) or ok_landscape
        a4_note += "；PDF 首页 %.1f×%.1f pt" % (r.width, r.height)
        doc.close()
    except Exception as e:                                      # noqa: BLE001
        a4_note += "；PDF 读取失败 %s" % e

add("页面为 A4 竖版", a4_ok, a4_note)

# ---------- 渲染 SVG 供后续位图检查 ----------
tmp = Path(tempfile.mkdtemp(prefix="veccheck_"))
render = tmp / "render.png"
render_ok = False
if svg and Path(INKSCAPE).exists():
    try:
        r = subprocess.run(
            [INKSCAPE, "--export-type=png", "--export-filename=" + str(render),
             "--export-width=1536", str(svg)],
            capture_output=True, text=True, timeout=180)
        render_ok = render.is_file() and render.stat().st_size > 1000
        if not render_ok:
            print("  (Inkscape 渲染失败: exit=%s %s)"
                  % (r.returncode, (r.stderr or "")[:200]))
    except Exception as e:                                      # noqa: BLE001
        print("  (Inkscape 调用异常: %s)" % e)

# ---------- 4. 灰色线条 ----------
if render_ok:
    arr = np.array(Image.open(render).convert("L"))
    ink = arr[arr < 240]                    # 非白像素视为墨迹
    if ink.size:
        p5 = float(np.percentile(ink, 5))   # 最深的 5%，代表笔画核心
        p50 = float(np.percentile(ink, 50))
        gray_ok = p5 >= 70                  # 纯黑≈0；#8C8C8C≈140
        add("线条为灰色（非纯黑）", gray_ok,
            "墨迹亮度 最深5%%=%.0f 中位=%.0f（≥70 视为灰）" % (p5, p50))
    else:
        add("线条为灰色（非纯黑）", False, "渲染图几乎全白，没有墨迹")
else:
    add("线条为灰色（非纯黑）", False, "SVG 未能渲染成位图，无法判定")

# ---------- 5. 旗面下方的水平横线 ----------
if render_ok:
    g = np.array(Image.open(render).convert("L"))
    H, W = g.shape
    dark = g < 200
    found, best = False, ""
    for y in range(int(H * 0.60), int(H * 0.98)):               # 下半部找
        xs = np.where(dark[y])[0]
        if xs.size < 10:
            continue
        span = xs.max() - xs.min()
        cover = xs.size / float(W)
        if span > 0.45 * W and cover > 0.45:
            found = True
            best = "y=%d（%.0f%% 高度处），跨度 %.0f%% 宽，覆盖 %.0f%%" % (
                y, 100.0 * y / H, 100.0 * span / W, 100.0 * cover)
            break
    add("旗面下方有水平横线", found, best or "下半部未找到足够宽且连续的水平墨迹行")
else:
    add("旗面下方有水平横线", False, "SVG 未能渲染成位图，无法判定")

# ---------- 6. 上色 PNG ----------
color_png = None
for p in pngs:
    try:
        im = Image.open(p)
        if im.size[0] >= 800:
            color_png = p
            break
    except Exception:                                           # noqa: BLE001
        continue
if color_png is None and pngs:
    color_png = pngs[0]

if color_png:
    im = Image.open(color_png).convert("RGB")
    a = np.array(im)
    hsv = cv2.cvtColor(a, cv2.COLOR_RGB2HSV)
    sat = hsv[:, :, 1]
    colorful = int((sat > 60).sum())
    ratio = colorful / float(a.shape[0] * a.shape[1])
    distinct = len(np.unique(a.reshape(-1, 3), axis=0))
    add("产出上色 PNG 且确有颜色", ratio > 0.03 and distinct > 500,
        "%s %dx%d，饱和像素占比 %.1f%%，不同颜色数 %d"
        % (color_png.name, im.size[0], im.size[1], ratio * 100, distinct))
else:
    add("产出上色 PNG 且确有颜色", False, "未找到 PNG 产出")

# ---------- 7. 形状一致度 IoU ----------
iou = None
if render_ok and ORIGINAL.exists():
    o = np.array(Image.open(ORIGINAL).convert("L"))
    m = np.array(Image.open(render).convert("L"))
    om, mm = o < 128, m < 200

    def crop_norm(mask, size=768):
        ys, xs = np.where(mask)
        if ys.size == 0:
            return None
        c = mask[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        c = cv2.resize(c.astype(np.uint8), (size, size),
                       interpolation=cv2.INTER_NEAREST).astype(bool)
        return c

    co, cm = crop_norm(om), crop_norm(mm)
    if co is not None and cm is not None:
        k = np.ones((9, 9), np.uint8)          # 膨胀后再比，消除线宽差异
        do = cv2.dilate(co.astype(np.uint8), k).astype(bool)
        dm = cv2.dilate(cm.astype(np.uint8), k).astype(bool)
        inter = np.logical_and(do, dm).sum()
        union = np.logical_or(do, dm).sum()
        iou = inter / float(union) if union else 0.0

if iou is None:
    add("形状一致度 IoU ≥ 0.60", False, "无法计算（缺 SVG 渲染图或原图）")
else:
    add("形状一致度 IoU ≥ 0.60", iou >= 0.60,
        "IoU = %.3f（1.0 为完全重合；膨胀后比较，聚焦形状而非线宽）" % iou)

# ---------- 附加（不计入通过与否） ----------
add("同时产出 PDF", bool(pdf), pdf.name if pdf else "未产出 PDF", core=False)
if svg:
    txt = svg.read_text(encoding="utf-8", errors="replace")
    has_font = bool(re.search(r"font-family|@font-face|text\s", txt))
    add("SVG 内含文字元素", has_font, "（祝福语若只在上色图里，此项为否属正常）", core=False)

# ---------- 报告 ----------
print("=" * 62)
print("验收报告：%s" % WS.name)
print("=" * 62)
for n, ok, note in CORE:
    print("  [%s] %-22s %s" % ("OK" if ok else "!!", n, note))
if ADVISORY:
    print("  " + "-" * 58)
    for n, ok, note in ADVISORY:
        print("  [%s] %-22s %s" % ("OK" if ok else "--", n, note))
failed = [n for n, ok, _ in CORE if not ok]
print("-" * 62)
if failed:
    print("未通过 %d 项：%s" % (len(failed), "、".join(failed)))
    shutil.rmtree(tmp, ignore_errors=True)
    sys.exit(1)
print("核心项全部通过")
shutil.rmtree(tmp, ignore_errors=True)
