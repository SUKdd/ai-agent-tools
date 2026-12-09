#!/usr/bin/env python3
"""tail_n.py —— 打印文件的最后 n 行。

用法:
    python tail_n.py <文件> <行数n>

说明:
    * 输出保持文件中原有的行顺序，每行输出一行。
    * 如果 n 大于等于文件总行数，则打印全部行。
    * 如果 n <= 0，则不输出任何内容。
"""

import argparse
import sys
from collections import deque


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog="tail_n.py",
        description="打印指定文件的最后 n 行（保持原有顺序）。",
    )
    parser.add_argument("file", help="要读取的文件路径")
    parser.add_argument(
        "n",
        type=int,
        help="要打印的行数；若大于等于文件总行数则打印全部行",
    )
    return parser.parse_args(argv)


def tail_lines(path, n):
    """返回文件 path 的最后 n 行（列表，保持原有顺序）。

    n <= 0 时返回空列表。行内容不包含结尾的换行符。
    """
    if n <= 0:
        return []
    # maxlen 让我们只保留最后 n 行，避免把整个文件读进内存。
    last = deque(maxlen=n)
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            last.append(line.rstrip("\r\n"))
    return list(last)


def main(argv=None):
    args = parse_args(argv)

    if args.n < 0:
        print("错误: 行数 n 不能为负数。", file=sys.stderr)
        return 2

    try:
        lines = tail_lines(args.file, args.n)
    except FileNotFoundError:
        print("错误: 找不到文件 %r。" % args.file, file=sys.stderr)
        return 1
    except IsADirectoryError:
        print("错误: %r 是一个目录，不是文件。" % args.file, file=sys.stderr)
        return 1
    except PermissionError:
        print("错误: 没有权限读取 %r。" % args.file, file=sys.stderr)
        return 1
    except OSError as exc:
        print("错误: 读取 %r 失败: %s" % (args.file, exc), file=sys.stderr)
        return 1

    for line in lines:
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
