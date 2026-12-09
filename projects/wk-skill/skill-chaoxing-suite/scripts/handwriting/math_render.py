# -*- coding: utf-8 -*-
"""人类手写风格的数学排版渲染器。
- 上下标：缩小字号 + 抬高/压低基线（而不是写成 x1^2 这种文本）
- 矩阵 [[a,b],[c,d]]：分行成列，两侧画手写括号
- 分数 \\frac{a}{b}：分子在上、横线、分母在下
- 每个字形带随机的位移/旋转/字号扰动；行距、字距、行首缩进也可随机
"""
import math
import random
import re
from PIL import Image, ImageDraw, ImageFont

FRAC_RE = re.compile(r"\\frac\{([^{}]*)\}\{([^{}]*)\}")
MATRIX_RE = re.compile(r"\[\[(.+?)\]\]", re.S)
# 上下标取值遇到这些字符就停（含中文标点，否则"，后面的字"会被吞成下标）
STOP = set(" \t,;=+)]}^_*/，。；：、！？（）【】“”‘’")


def is_cjk(ch):
    return "\u4e00" <= ch <= "\u9fff"


GREEK = {
    "alpha": "α", "beta": "β", "lambda": "λ", "mu": "μ", "theta": "θ", "pi": "π",
    "sigma": "σ", "omega": "ω", "eta": "η", "rho": "ρ", "phi": "φ", "psi": "ψ",
}


def parse_atoms(s):
    """把一行文本切成原子：{ch, sup, sub} / {matrix:[[..]]} / {frac:(num,den)}"""
    atoms, i = [], 0
    while i < len(s):
        if s.startswith("\\frac", i):
            m = FRAC_RE.match(s, i)
            if m:
                atoms.append({"frac": (m.group(1), m.group(2))})
                i = m.end()
                continue
        if s.startswith("[[", i):
            m = MATRIX_RE.match(s, i)
            if m:
                rows = [c.split(",") for c in re.split(r"\]\s*,\s*\[", m.group(1))]
                atoms.append({"matrix": [[x.strip() for x in r] for r in rows]})
                i = m.end()
                continue
        ch = s[i]
        if ch in "_^":
            j = i + 1
            if j < len(s) and s[j] == "{":
                k = s.find("}", j)
                payload, j = (s[j + 1:k], k + 1) if k > 0 else (s[j + 1:], len(s))
            else:
                k = j
                while k < len(s) and s[k] not in STOP and not is_cjk(s[k]):
                    k += 1
                if k > j and "-" in s[j + 1:k]:
                    k = s.index("-", j + 1)
                payload, j = s[j:k], k
            if atoms and "ch" in atoms[-1]:
                atoms[-1]["sup" if ch == "^" else "sub"] = payload
            else:
                atoms.append({"ch": "", "sup" if ch == "^" else "sub": payload})
            i = j
            continue
        if ch in "{}":
            i += 1
            continue
        atoms.append({"ch": ch})
        i += 1
    return atoms



class Ink:
    def __init__(self, color):
        self.color = color

    def stamp(self, img, mask, pos):
        if mask.size[0] < 1 or mask.size[1] < 1:
            return
        pad = Image.new("RGB", mask.size, self.color)
        img.paste(pad, pos, mask)


class Renderer:
    """按"行带"排版：每行先算出需要多高（矩阵/分数会撑高），再决定基线。"""

    def __init__(self, font_path, size, ink, width, sig):
        self.path = font_path
        self.size = size
        self.ink = Ink(ink)
        self.width = width
        self.sig = sig
        self._fonts = {}
        self.left = 46
        self.right = 46
        self.top = 50

    def font(self, fs):
        fs = max(8, int(round(fs)))
        if fs not in self._fonts:
            self._fonts[fs] = ImageFont.truetype(self.path, fs)
        return self._fonts[fs]

    def gauss(self, sigma):
        return random.gauss(0, sigma) if sigma else 0.0

    # ---------- 基本绘制 ----------
    def draw_char(self, img, ch, x, baseline, fs):
        f = self.font(fs)
        w = max(2, int(fs * 2.4))
        h = max(2, int(fs * 2.4))
        mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(mask).text((w / 2, h * 0.72), ch, font=f, fill=255, anchor="ms")
        rot = self.gauss(self.sig["theta"]) * 57.2958
        if abs(rot) > 0.3:
            mask = mask.rotate(rot, resample=Image.BICUBIC, expand=False)
        self.ink.stamp(img, mask, (int(x - w / 2), int(baseline - h * 0.72)))
        return f.getlength(ch)

    def draw_script(self, img, payload, x, baseline, fs):
        sfs = fs * 0.62
        cx = x
        for ch in payload:
            if ch in "{}":
                continue
            f = self.font(sfs)
            if ch != " ":
                self.draw_char(img, ch, cx + f.getlength(ch) / 2, baseline, sfs)
            cx += f.getlength(ch) * (0.95 + self.gauss(self.sig["ws"]))
        return cx - x

    # ---------- 尺寸测量 ----------
    def measure(self, a, fs):
        """返回 (宽度, 基线以上高度, 基线以下深度)"""
        if "ch" in a:
            f = self.font(fs)
            ch = a["ch"]
            w = f.getlength(ch) * (0.96 + self.gauss(self.sig["ws"]))
            if a.get("sub"):
                w += self.font(fs * 0.62).getlength(a["sub"]) + fs * 0.06
            if a.get("sup"):
                w += self.font(fs * 0.62).getlength(a["sup"]) + fs * 0.06
            return max(w, fs * 0.28 if ch == " " else 0), fs * 1.0, fs * 0.32
        if "matrix" in a:
            rows = a["matrix"]
            fs2, colw, gap, pad, bw = self.matrix_metrics(rows, fs)
            h = fs2 * 1.62 * len(rows)
            w = pad * 2 + sum(colw) + gap * max(0, len(colw) - 1) + bw * 1.7
            return w, h / 2 + fs2 * 0.35, h / 2 + fs2 * 0.35
        if "frac" in a:
            n, d = a["frac"]
            f = self.font(fs * 0.8)
            return max(f.getlength(n), f.getlength(d)) + fs * 0.55, fs * 1.05, fs * 0.95
        return fs * 0.3, fs, fs * 0.3

    # ---------- 块绘制 ----------
    def matrix_metrics(self, rows, fs):
        fs2 = fs * 0.74
        f = self.font(fs2)
        cols = max(len(r) for r in rows)
        colw = [max([f.getlength(str(r[c])) if c < len(r) else 0 for r in rows] or [0]) for c in range(cols)]
        return fs2, colw, fs2 * 0.85, fs * 0.46, max(6, fs * 0.34)

    def draw_matrix(self, img, rows, x, baseline, fs):
        fs2, colw, cell_gap, left_pad, bw = self.matrix_metrics(rows, fs)
        f = self.font(fs2)
        cols = len(colw)
        line_h = fs2 * 1.62
        total_h = line_h * len(rows)
        top = baseline - total_h / 2
        cell_x = x + left_pad + bw * 0.9
        for r, row in enumerate(rows):
            base = top + line_h * r + fs2 * 1.02
            for c in range(cols):
                txt = str(row[c]) if c < len(row) else ""
                cx = cell_x + sum(colw[:c]) + cell_gap * c + colw[c] / 2 - f.getlength(txt) / 2
                for at in parse_atoms(txt):
                    cx += self.draw_atom(img, at, cx, base, fs2)
        # 手写括号：两段弧，带轻微抖动
        d = ImageDraw.Draw(img)
        span = total_h + fs2 * 0.5
        d.arc([x, top - fs2 * 0.25, x + bw * 1.5, top + span], start=96, end=264,
              fill=self.ink.color, width=max(2, int(fs * 0.06)))
        rx = x + left_pad + sum(colw) + cell_gap * max(0, cols - 1) + bw * 1.1
        d.arc([rx, top - fs2 * 0.25, rx + bw * 1.5, top + span], start=-84, end=84,
              fill=self.ink.color, width=max(2, int(fs * 0.06)))
        return left_pad * 2 + sum(colw) + cell_gap * max(0, cols - 1) + bw * 1.7

    def draw_frac(self, img, num, den, x, baseline, fs):
        f = self.font(fs * 0.8)
        nw, dw = f.getlength(num), f.getlength(den)
        w = max(nw, dw) + fs * 0.55
        cx = x + (w - nw) / 2
        for at in parse_atoms(num):
            cx += self.draw_atom(img, at, cx, baseline - fs * 0.55, fs * 0.8)
        cx = x + (w - dw) / 2
        for at in parse_atoms(den):
            cx += self.draw_atom(img, at, cx, baseline + fs * 0.72, fs * 0.8)
        ly = baseline + fs * 0.10 + self.gauss(1.0)
        ImageDraw.Draw(img).line([x + fs * 0.1, ly, x + w - fs * 0.1, ly + self.gauss(0.9)],
                                 fill=self.ink.color, width=max(1, int(fs * 0.05)))
        return w + fs * 0.2

    def draw_atom(self, img, a, x, baseline, fs):
        if "ch" in a:
            f = self.font(fs)
            ch = a["ch"]
            adv = f.getlength(ch) * (0.96 + self.gauss(self.sig["ws"]))
            if ch != " ":
                self.draw_char(img, ch, x + adv / 2 + self.gauss(self.sig["px"]),
                               baseline + self.gauss(self.sig["py"]),
                               fs * (1 + self.gauss(self.sig["fs"])))
            total = adv
            if a.get("sub"):
                total += self.draw_script(img, a["sub"], x + adv, baseline + fs * 0.20, fs) + fs * 0.05
            if a.get("sup"):
                total += self.draw_script(img, a["sup"], x + total, baseline - fs * 0.40, fs) + fs * 0.05
            return total
        if "matrix" in a:
            return self.draw_matrix(img, a["matrix"], x, baseline, fs)
        if "frac" in a:
            return self.draw_frac(img, a["frac"][0], a["frac"][1], x, baseline, fs)
        return fs * 0.3

    # ---------- 整页 ----------
    def render(self, text):
        fs = self.size
        img = Image.new("RGB", (self.width, 4600), (255, 255, 255))
        y = self.top
        for raw in text.split("\n"):
            line = raw.rstrip()
            if not line.strip():
                y += fs * 1.9
                continue
            atoms = parse_atoms(line)
            above = max([self.measure(a, fs)[1] for a in atoms] or [fs])
            below = max([self.measure(a, fs)[2] for a in atoms] or [fs * 0.3])
            base = y + above
            x = self.left + abs(self.gauss(3.0 + self.sig["ls"] * 40))
            for a in atoms:
                w = self.measure(a, fs)[0]
                if x + w > self.width - self.right:
                    y = base + below + fs * 0.45
                    base = y + above
                    x = self.left + abs(self.gauss(3.0 + self.sig["ls"] * 40))
                self.draw_atom(img, a, x, base, fs)
                x += w
            y = base + below + fs * (0.55 + self.gauss(self.sig["ls"] * 1.5))
        bbox = Image.eval(img.convert("L"), lambda p: 255 - p).getbbox()
        if bbox:
            pad = 34
            img = img.crop((max(0, bbox[0] - pad), max(0, bbox[1] - pad),
                            min(img.width, bbox[2] + pad), min(img.height, bbox[3] + pad)))
        return img


def render_math(text, font_path, size=34, ink=(20, 20, 20), width=1000,
                fs_sigma=0.035, ws_sigma=0.09, ls_sigma=0.10,
                px_sigma=1.6, py_sigma=1.3, theta_sigma=0.09):
    sig = dict(fs=fs_sigma, ws=ws_sigma, ls=ls_sigma, px=px_sigma, py=py_sigma, theta=theta_sigma)
    return Renderer(font_path, size, ink, width, sig).render(text)
