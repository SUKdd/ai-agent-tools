#!/usr/bin/env python3
"""按列名对 CSV 中的整数列求和。

用法:
    python csv_sum.py <csv文件> --col <列名>

CSV 第一行必须是表头，脚本会用列名定位目标列，
然后打印该列所有数值的整数和（数值只含整数，可能为负）。
"""

import argparse
import csv
import sys


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="对 CSV 文件中指定列的整数求和。"
    )
    parser.add_argument("csv_file", metavar="CSV_FILE", help="CSV 文件路径")
    parser.add_argument(
        "--col",
        required=True,
        help="要求和的列名（必须出现在表头中）",
    )
    return parser.parse_args(argv)


def sum_column(reader, fieldnames, col):
    """返回指定列的整数和。"""
    if fieldnames is None:
        raise ValueError("CSV 文件为空，找不到表头")

    names = [name.strip() if name is not None else "" for name in fieldnames]
    if col not in names:
        raise ValueError(
            "表头中不存在列 %r，可用列: %s" % (col, ", ".join(names))
        )
    index = names.index(col)

    total = 0
    for lineno, row in enumerate(reader, start=2):
        if not row:
            continue
        if index >= len(row):
            continue
        cell = (row[index] or "").strip()
        if not cell:
            continue
        try:
            total += int(cell)
        except ValueError:
            raise ValueError(
                "第 %d 行列 %r 的值 %r 不是整数" % (lineno, col, cell)
            )
    return total


def main(argv=None):
    args = parse_args(argv)
    try:
        with open(args.csv_file, newline="", encoding="utf-8-sig") as f:
            reader = csv.reader(f)
            fieldnames = next(reader, None)
            total = sum_column(reader, fieldnames, args.col)
    except OSError as exc:
        print("无法读取文件 %s: %s" % (args.csv_file, exc), file=sys.stderr)
        return 1
    except ValueError as exc:
        print("错误: %s" % exc, file=sys.stderr)
        return 1

    print(total)
    return 0


if __name__ == "__main__":
    sys.exit(main())
