# -*- coding: utf-8 -*-
"""把代码/运行输出渲染成"编辑器/终端"风格的 PNG，用于作业贴图。
用法:
  python render_code.py --mode code   --file solve.py --lang python --out code.png
  python render_code.py --mode output --file out.txt  --title "python3 solve.py" --out out.png
"""
import argparse, json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

KW = {
    "python": r"\b(def|return|for|while|if|elif|else|import|from|as|in|not|and|or|class|lambda|with|try|except|print|range|len|abs|float|int|True|False|None)\b",
    "node": r"\b(function|return|for|while|if|else|const|let|var|import|from|async|await|class|new|console|Math|true|false|null)\b",
    "matlab": r"\b(function|end|for|while|if|else|elseif|return|disp|fprintf|sprintf|zeros|ones|eye|norm|max|min)\b",
}
C_BG, C_BAR, C_TXT, C_MUT, C_KEY, C_STR, C_NUM, C_COM, C_GUT = (
    "#1e1e2e", "#181825", "#e6e9f0", "#7f849c", "#cba6f7", "#a6e3a1", "#fab387", "#6c7086", "#313244")


def find_mono():
    cands = [
        "/usr/share/fonts/winfonts/consola.ttf",
        "/usr/share/fonts/winfonts/CascadiaMono.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/TTF/DejaVuSansMono.ttf",
        "C:/Windows/Fonts/consola.ttf",
        "C:/Windows/Fonts/cour.ttf",
        "/System/Library/Fonts/Menlo.ttc",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
    ]
    for c in cands:
        if os.path.exists(c):
            return c
    try:
        out = subprocess.check_output(["fc-match", "-f", "%{file}", "monospace"]).decode().strip()
        if out and os.path.exists(out):
            return out
    except Exception:
        pass
    return None


CJK_FONTS = [
    "/usr/share/fonts/winfonts/simsun.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/simsun.ttc",
]


def has_cjk(s):
    return any("\u4e00" <= ch <= "\u9fff" for ch in s)


def cjk_font(size):
    for c in CJK_FONTS:
        if os.path.exists(c):
            try:
                return ImageFont.truetype(c, size)
            except Exception:
                pass
    return font(size)


def pick_font(text, size):
    """含中文时用中文字体（否则输出会是方块）"""
    return cjk_font(size) if has_cjk(text) else font(size)


def font(size):
    p = find_mono()
    if p:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            pass
    try:
        return ImageFont.truetype("DejaVuSansMono.ttf", size)
    except Exception:
        return ImageFont.load_default()


def draw_code(d, lines, x, y, fs, f, lang):
    kw = re.compile(KW.get(lang, KW["python"]))
    for i, raw in enumerate(lines):
        lx = x
        s = raw.rstrip("\n")
        # 行号
        d.text((x - fs * 0.2, y), str(i + 1).rjust(3), font=f, fill=C_GUT, anchor="ra")
        pos = 0
        # 注释优先整体染色
        m = re.search(r"(#|//).*$", s)
        code, comment = (s[:m.start()], s[m.start():]) if m else (s, "")
        for tok in re.finditer(r"('[^']*'|\"[^\"]*\")|(\b\d+\.?\d*\b)|([A-Za-z_][A-Za-z_0-9]*)", code):
            start, end = tok.span()
            if start > pos:
                lx_gap = f.getlength(code[pos:start])
                d.text((lx, y), code[pos:start], font=f, fill=C_TXT, anchor="la")
                lx += lx_gap
            t = tok.group(0)
            if tok.group(1):
                col = C_STR
            elif tok.group(2):
                col = C_NUM
            elif kw.fullmatch(t):
                col = C_KEY
            else:
                col = C_TXT
            d.text((lx, y), t, font=f, fill=col, anchor="la")
            lx += f.getlength(t)
            pos = end
        if pos < len(code):
            d.text((lx, y), code[pos:], font=f, fill=C_TXT, anchor="la")
            lx += f.getlength(code[pos:])
        if comment:
            d.text((lx, y), comment, font=f, fill=C_COM, anchor="la")
        y += fs * 1.55
    return y


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default="code", choices=["code", "output"])
    ap.add_argument("--file", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--lang", default="python")
    ap.add_argument("--title", default="")
    ap.add_argument("--fs", type=int, default=16)
    a = ap.parse_args()

    lines = open(a.file, encoding="utf-8", errors="replace").read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    lines = lines or [""]
    fs = a.fs
    f = pick_font("".join(lines), fs)
    lh = fs * 1.55
    gutter = fs * 4.2
    w_text = max(f.getlength(s) for s in lines) if lines else 0
    w = int(max(560, min(1500, w_text + gutter + fs * 3)))
    body_h = int(lh * len(lines) + fs * 2.2)
    pad = int(fs * 1.6)
    bar_h = int(fs * 2.6)
    H = body_h + bar_h

    img = Image.new("RGB", (w, H), C_BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, bar_h], fill=C_BAR)
    for i, col in enumerate(["#f38ba8", "#f9e2af", "#a6e3a1"]):
        cx = int(fs * (1.0 + i * 1.1)); cy = bar_h // 2
        d.ellipse([cx - fs * 0.32, cy - fs * 0.32, cx + fs * 0.32, cy + fs * 0.32], fill=col)
    title = a.title or os.path.basename(a.file)
    d.text((int(fs * 4.6), bar_h // 2), title, font=font(int(fs * 0.82)), fill=C_MUT, anchor="lm")

    if a.mode == "code":
        draw_code(d, lines, gutter, bar_h + fs * 1.1, fs, f, a.lang)
    else:
        y = bar_h + fs * 1.1
        prompt = a.title or "python3 solve.py"
        d.text((pad, y), "$ " + prompt, font=f, fill=C_STR, anchor="la")
        y += lh
        for s in lines:
            d.text((pad, y), s, font=f, fill=C_TXT, anchor="la")
            y += lh

    img.save(a.out, "PNG")
    print(json.dumps({"path": a.out, "width": img.width, "height": img.height}, ensure_ascii=False))


if __name__ == "__main__":
    main()
