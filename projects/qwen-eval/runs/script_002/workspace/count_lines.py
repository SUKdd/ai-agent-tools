#!/usr/bin/env python3
"""统计一个目录下各扩展名文件的代码行数。

用法:
    python count_lines.py <目录>

规则:
    * 递归遍历 <目录> 下的所有文件（包含隐藏文件/目录）。
    * 按扩展名（小写、不含点，如 ``py``、``txt``）分别累加行数；
      没有扩展名的文件归到 ``"(none)"``。
    * 行数按「文本按换行切分后的行数」计算，最后一行即使没有换行符也算一行；
      空文件算 0 行。
    * 结果以 JSON 打印到 stdout，key 按字母升序，
      例如 ``{"(none)": 1, "py": 5, "txt": 6}``。
    * 读文件统一使用 utf-8，无法解码的字节用替换字符兜底，脚本不会因此崩溃。
"""

import json
import os
import sys

NO_EXT_KEY = "(none)"


def count_lines_in_file(path):
    """返回单个文件的行数，读取失败时返回 0（不让脚本崩掉）。"""
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fp:
            text = fp.read()
    except (OSError, UnicodeError, ValueError):
        return 0

    if not text:
        return 0

    lines = text.split("\n")
    # 文件以换行符结尾时，split 会多出一个空串，它不算新的一行。
    if lines and lines[-1] == "":
        lines.pop()
    return len(lines)


def extension_of(filename):
    """取小写、不含点的扩展名；没有扩展名时返回 "(none)"。"""
    ext = os.path.splitext(filename)[1].lstrip(".").lower()
    return ext if ext else NO_EXT_KEY


def collect(directory):
    """递归统计目录下各扩展名的行数，返回 dict。"""
    stats = {}
    for root, dirs, files in os.walk(directory):
        dirs.sort()
        for name in sorted(files):
            path = os.path.join(root, name)
            if not os.path.isfile(path):
                continue
            key = extension_of(name)
            stats[key] = stats.get(key, 0) + count_lines_in_file(path)
    return stats


def main(argv):
    if len(argv) != 2:
        sys.stderr.write("用法: python count_lines.py <目录>\n")
        return 2

    directory = argv[1]
    if not os.path.isdir(directory):
        sys.stderr.write("错误: 目录不存在或不是目录: %s\n" % directory)
        return 2

    stats = collect(directory)
    print(json.dumps(stats, sort_keys=True, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
