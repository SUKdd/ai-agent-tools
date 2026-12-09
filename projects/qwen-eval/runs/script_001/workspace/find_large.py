#!/usr/bin/env python3
"""列出目录中体积较大的文件。

用法:
    python find_large.py <目录> [--min-bytes N]

递归遍历 <目录> 下的所有文件（不包含目录本身），输出大小严格大于
--min-bytes（默认 1024）的文件。每行格式为 "大小<TAB>路径"，路径是相对
<目录> 的路径，分隔符统一使用 "/"。结果按大小从大到小排序，大小相同时按
路径升序排序。
"""

import argparse
import os
import sys

DEFAULT_MIN_BYTES = 1024


def to_posix(path):
    """把路径分隔符统一成 '/'。"""
    path = path.replace(os.sep, "/")
    if os.altsep:
        path = path.replace(os.altsep, "/")
    return path


def collect_files(root, min_bytes):
    """递归收集大小严格大于 min_bytes 的文件，返回 (size, relpath) 列表。"""
    found = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        for name in sorted(filenames):
            full = os.path.join(dirpath, name)
            try:
                size = os.path.getsize(full)
            except OSError:
                # 无权限、悬空软链接等，直接跳过
                continue
            if size > min_bytes:
                rel = to_posix(os.path.relpath(full, root))
                found.append((size, rel))
    return found


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="find_large.py",
        description="递归列出目录中大小严格大于 --min-bytes 的文件。",
    )
    parser.add_argument("directory", metavar="目录", help="要扫描的目录")
    parser.add_argument(
        "--min-bytes",
        type=int,
        default=DEFAULT_MIN_BYTES,
        metavar="N",
        help="大小阈值（字节），只输出严格大于该值的文件，默认 %(default)s",
    )
    args = parser.parse_args(argv)

    root = args.directory
    if not os.path.isdir(root):
        print("错误: 目录不存在或不是目录: %s" % root, file=sys.stderr)
        return 2
    if args.min_bytes < 0:
        print("错误: --min-bytes 不能为负数: %d" % args.min_bytes, file=sys.stderr)
        return 2

    entries = collect_files(root, args.min_bytes)
    entries.sort(key=lambda item: (-item[0], item[1]))

    out = sys.stdout
    for size, rel in entries:
        out.write("%d\t%s\n" % (size, rel))
    return 0


if __name__ == "__main__":
    sys.exit(main())
