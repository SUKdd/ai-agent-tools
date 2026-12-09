#!/usr/bin/env python3
"""json_pretty.py —— 把 JSON 文件格式化输出。

用法:
    python json_pretty.py <输入json> <输出json>

行为:
    * 缩进 2 个空格
    * 对象的键按字典序排序
    * 保留中文（ensure_ascii=False，不转义成 \\uXXXX）
    * 以 UTF-8 编码读写，输出末尾补一个换行
"""

from __future__ import annotations

import argparse
import json
import sys


def prettify(src: str, dst: str) -> None:
    """读取 src 中的 JSON，格式化后写入 dst。"""
    try:
        with open(src, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        raise SystemExit(f"错误: 找不到输入文件 {src!r}")
    except UnicodeDecodeError as exc:
        raise SystemExit(f"错误: 输入文件 {src!r} 不是合法的 UTF-8 文本: {exc}")
    except json.JSONDecodeError as exc:
        raise SystemExit(f"错误: 输入文件 {src!r} 不是合法的 JSON: {exc}")

    text = json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True)

    try:
        with open(dst, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
            f.write("\n")
    except OSError as exc:
        raise SystemExit(f"错误: 无法写入输出文件 {dst!r}: {exc}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="json_pretty.py",
        description="格式化 JSON：缩进 2 空格、键按字典序排序、保留中文。",
    )
    parser.add_argument("input", help="输入的 JSON 文件路径")
    parser.add_argument("output", help="输出的 JSON 文件路径")
    args = parser.parse_args(argv)

    prettify(args.input, args.output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
