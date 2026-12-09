# -*- coding: utf-8 -*-
"""把纯文本渲染成手写体图片（handright + 手写字体）。
用法:
  python render_handwriting.py --text-file a.txt --out out.png [--font 云烟体] [--size 34] [--width 1000] [--ink black|blue]
输出: 打印 JSON（{"pages": ["out-1.png", ...]}），多页时按 -1/-2 命名。
"""
import argparse, json, math, sys
from pathlib import Path

from PIL import Image, ImageFont
from handright import Template, handwrite

HERE = Path(__file__).resolve().parent
FONTS = HERE / "fonts"

INK = {"black": (20, 20, 20), "blue": (22, 54, 140), "darkblue": (18, 40, 110)}

# 手写字体缺字形时用 ASCII 近似，避免出现空白
NORMALIZE = {
    "∇": "grad ", "∂": "d", "∈": " in ", "≤": "<=", "≥": ">=", "≠": "!=",
    "×": "x", "·": ".", "−": "-", "–": "-", "∑": "sum ", "√": "sqrt",
    "∞": "inf", "α": "a", "β": "b", "λ": "l", "μ": "u", "θ": "t",
    "≤": "<=", "≈": "≈", "⊤": "T", "ᵀ": "T", "⁻¹": "^-1",
}


def normalize(text: str) -> str:
    for k, v in NORMALIZE.items():
        text = text.replace(k, v)
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--text-file", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--font", default="云烟体")
    ap.add_argument("--size", type=int, default=34)
    ap.add_argument("--width", type=int, default=1000)
    ap.add_argument("--line-spacing", type=int, default=0)
    ap.add_argument("--ink", default="black")
    ap.add_argument("--theta", type=float, default=0.09)
    ap.add_argument("--word-spacing", type=int, default=2)
    ap.add_argument("--math", default="auto", choices=["auto", "on", "off"],
                    help="数学公式排印：auto=含 ^ _ [[ \\frac 时启用")
    ap.add_argument("--fs-sigma", type=float, default=0.035, help="字号随机度")
    ap.add_argument("--ws-sigma", type=float, default=0.09, help="字距随机度")
    ap.add_argument("--ls-sigma", type=float, default=0.10, help="行距随机度")
    ap.add_argument("--px-sigma", type=float, default=1.6, help="水平抖动(px)")
    ap.add_argument("--py-sigma", type=float, default=1.3, help="垂直抖动(px)")
    a = ap.parse_args()

    text = normalize(Path(a.text_file).read_text(encoding="utf-8").strip())
    if not text:
        print(json.dumps({"error": "empty text"}), file=sys.stderr)
        return 2

    font_path = FONTS / f"{a.font}.ttf"
    if not font_path.exists():
        print(json.dumps({"error": f"font not found: {font_path}"}), file=sys.stderr)
        return 3

    size = a.size
    use_math = a.math == "on" or (a.math == "auto" and any(k in text for k in ("^", "_", "[[", "\\frac")))

    if use_math:
        from math_render import render_math
        im = render_math(
            text, str(font_path), size=size, ink=INK.get(a.ink, INK["black"]), width=a.width,
            fs_sigma=a.fs_sigma, ws_sigma=a.ws_sigma, ls_sigma=a.ls_sigma,
            px_sigma=a.px_sigma, py_sigma=a.py_sigma, theta_sigma=a.theta,
        )
        out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
        im.save(out, "PNG")
        print(json.dumps({"pages": [{"path": str(out), "width": im.width, "height": im.height}],
                          "count": 1, "math": True}, ensure_ascii=False))
        return 0

    line_spacing = a.line_spacing or int(size * 1.75)
    left = right = 40
    top = bottom = 40

    # 估算页高，避免 handright 因背景不足而分页
    usable = max(1, a.width - left - right)
    per_line = max(1, usable // max(1, size))
    lines = 0
    for ln in text.split("\n"):
        lines += max(1, math.ceil(len(ln) / per_line))
    height = top + bottom + max(per_line, lines * line_spacing) + 80

    font = ImageFont.truetype(str(font_path), size)
    bg = Image.new("RGB", (a.width, height), (255, 255, 255))
    tmpl = Template(
        background=bg,
        font=font,
        line_spacing=line_spacing,
        fill=INK.get(a.ink, INK["black"]),
        left_margin=left, right_margin=right, top_margin=top, bottom_margin=bottom,
        perturb_theta_sigma=a.theta,   # 倾斜扰动，越大越"潦草"
        word_spacing=a.word_spacing,
        line_spacing_sigma=a.ls_sigma * line_spacing,
        font_size_sigma=a.fs_sigma,
        word_spacing_sigma=a.ws_sigma * max(2, size * 0.2),
        perturb_x_sigma=a.px_sigma,
        perturb_y_sigma=a.py_sigma,
    )

    pages = list(handwrite(text, tmpl))
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    saved = []
    for i, im in enumerate(pages, 1):
        # 裁掉多余留白，只保留字迹 + 30px 边距
        bbox = Image.eval(im.convert("L"), lambda p: 255 - p).getbbox()
        if bbox:
            pad = 30
            im = im.crop((max(0, bbox[0] - pad), max(0, bbox[1] - pad),
                          min(im.width, bbox[2] + pad), min(im.height, bbox[3] + pad)))
        f = out if len(pages) == 1 else out.with_name(f"{out.stem}-{i}{out.suffix}")
        im.save(f, "PNG")
        saved.append({"path": str(f), "width": im.width, "height": im.height})

    print(json.dumps({"pages": saved, "count": len(saved)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
