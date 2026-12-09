#!/usr/bin/env python3
"""按行去重的小工具。

用法:
    python dedup_lines.py <输入文件> <输出文件>

行为:
    * 按行读取输入文件；
    * 去掉重复行，保留每行**第一次出现**时的先后顺序；
    * 把结果写入输出文件，每行末尾都带一个换行符（包括最后一行）。

说明:
    * 比较时忽略行尾的换行符，因此 "abc" 与 "abc\\n" 视为同一行；
    * 输入统一按文本读取，输出使用 "\\n" 作为行尾；
    * 输入文件与输出文件可以是同一个路径（内容会先全部读入内存）。
"""

import argparse
import sys


def dedup_lines(lines):
    """去掉重复行，保留每行第一次出现的顺序。

    :param lines: 可迭代的字符串（每行可以带或不带行尾换行符）
    :return: 去重后的行列表，行尾统一带 "\\n"
    """
    seen = set()
    result = []
    for line in lines:
        content = line.rstrip("\r\n")
        if content in seen:
            continue
        seen.add(content)
        result.append(content + "\n")
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="按行去重，保留每行第一次出现的顺序。"
    )
    parser.add_argument("input", help="输入文件路径")
    parser.add_argument("output", help="输出文件路径")
    parser.add_argument(
        "-e",
        "--encoding",
        default="utf-8",
        help="读写文件使用的编码（默认: utf-8）",
    )
    args = parser.parse_args(argv)

    try:
        with open(args.input, "r", encoding=args.encoding, newline="") as f:
            lines = f.readlines()
    except OSError as exc:
        print("读取输入文件失败: %s" % exc, file=sys.stderr)
        return 1
    except UnicodeDecodeError as exc:
        print("输入文件解码失败: %s" % exc, file=sys.stderr)
        return 1

    unique_lines = dedup_lines(lines)

    try:
        with open(args.output, "w", encoding=args.encoding, newline="\n") as f:
            f.writelines(unique_lines)
    except OSError as exc:
        print("写入输出文件失败: %s" % exc, file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
