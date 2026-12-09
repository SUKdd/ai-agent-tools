# -*- coding: utf-8 -*-
"""雨课堂作业题解密：用加密字体 + 字形映射表，把乱码题干/选项还原成真中文。
用法: python3 decode_problem.py <raw.json> <font.ttf> <mapping_file.json>
输出: 解密后的题目 JSON（stdout）
"""
import json
import re
import sys
import hashlib
import unicodedata

from bs4 import BeautifulSoup
from fontTools.ttLib import TTFont


def hash_glyph_commands(commands):
    return hashlib.sha1(json.dumps(commands, sort_keys=True).encode()).hexdigest()


def build_decrypt_map(font_path, mapping_file):
    """加密字体码位 -> 真字符"""
    with open(mapping_file, 'r', encoding='utf-8') as f:
        original = json.load(f)  # 字形命令 hash -> 真字符码位(int)
    font = TTFont(font_path)
    cmap = font.getBestCmap()
    glyph_to_codes = {}
    for code, name in cmap.items():
        glyph_to_codes.setdefault(name, []).append(code)
    dec = {}
    for glyph_name in font.getGlyphOrder():
        codes = glyph_to_codes.get(glyph_name, [])
        if not codes:
            continue
        glyph = font['glyf'][glyph_name]
        if glyph.numberOfContours > 0:
            commands = [f'CONTOUR_END:{glyph.endPtsOfContours}', f'COORDS:{glyph.coordinates}']
        elif glyph.isComposite():
            commands = ['COMPOSITE'] + [f'{c.glyphName}({c.x},{c.y})' for c in glyph.components]
        else:
            continue
        h = hash_glyph_commands(commands)
        if h in original:
            dec[codes[0]] = original[h]
    return dec


# CJK 部首补充区（U+2E80-2EFF）里 NFKC 不处理的字形，手工映射回常用汉字
RADICAL_FIX = {
    '⻢': '马', '⻚': '页', '⺠': '民', '⻛': '风', '⻅': '见', '⻘': '青',
    '⻔': '门', '⻋': '车', '⻓': '长', '⻙': '韦', '⻜': '飞', '⻠': '食',
    '⻥': '鱼', '⻦': '鸟', '⻧': '卤', '⻩': '黄', '⻮': '齿', '⻰': '龙',
    '⻳': '龟', '⻬': '齐', '⺮': '竹', '⺷': '羊', '⺶': '羊', '⺼': '肉',
    '⺌': '小', '⺍': '小', '⺮': '竹', '⺻': '聿', '⺾': '艹', '⻂': '衣',
    '⻃': '西', '⻄': '西', '⻆': '角', '⻉': '贝', '⻊': '足', '⻌': '辶',
    '⻎': '辶', '⻏': '阝', '⻑': '长', '⻒': '镸', '⻝': '食', '⻞': '食',
}

SPAN_RE = re.compile(r'<span class="xuetangx-com-encrypted-font">(.*?)</span>', re.S)


def decrypt_html(html, dec):
    def rep(m):
        return ''.join(chr(dec.get(ord(c), ord(c))) for c in m.group(1))
    html = SPAN_RE.sub(rep, html or '')
    # 解密后的字符也统一做 NFKC（把康熙部首/兼容字形转成普通汉字）
    text = BeautifulSoup(html, 'html.parser').get_text('\n', strip=True)
    text = unicodedata.normalize('NFKC', text)
    text = ''.join(RADICAL_FIX.get(ch, ch) for ch in text)
    text = re.sub(r'[ \t]+', ' ', text)
    return '\n'.join(line.strip() for line in text.split('\n') if line.strip())


def main():
    raw_file, font_file, mapping_file = sys.argv[1], sys.argv[2], sys.argv[3]
    raw = json.load(open(raw_file, encoding='utf-8'))
    dec = build_decrypt_map(font_file, mapping_file)
    out = []
    for q in raw.get('questions', []):
        body = decrypt_html(q.get('bodyHTML', ''), dec)
        opts = []
        for o in q.get('opts', []):
            if not o.get('value') and not o.get('html'):
                continue
            text = decrypt_html(o.get('html', ''), dec)
            opts.append({'value': (o.get('value') or '').strip(), 'text': text, 'checked': bool(o.get('checked'))})
        at = q.get('answerType', '')
        kind = '多选' if 'checkbox' in at else ('判断' if ('判断' in q.get('type', '') or len(opts) <= 2 and all(o['value'] in ('A', 'B') for o in opts) and '判断' in q.get('type', '')) else '单选')
        out.append({
            'order': q.get('order'),
            'type': q.get('type', ''),
            'kind': kind,
            'body': body,
            'opts': opts,
        })
    print(json.dumps({'href': raw.get('href'), 'progress': raw.get('progress'), 'questions': out}, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
