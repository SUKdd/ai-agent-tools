#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""批量修改目录下（不递归）文件的扩展名。

用法:
    python rename_ext.py <目录> <旧后缀> <新后缀>

例如:
    python rename_ext.py ./docs .txt .md

只处理该目录第一层中、文件名以 <旧后缀> 结尾的普通文件，
把它们重命名为以 <新后缀> 结尾的同名文件，最后打印被重命名的文件个数。
"""

import argparse
import os
import sys


def normalize_suffix(suffix):
    """把 'txt' / '.txt' 统一成 '.txt'。"""
    suffix = suffix.strip()
    if not suffix:
        raise ValueError("后缀不能为空")
    if not suffix.startswith("."):
        suffix = "." + suffix
    if suffix == ".":
        raise ValueError("后缀不能只是 '.'")
    return suffix


def rename_extensions(directory, old_suffix, new_suffix):
    """重命名 directory 下（不递归）以 old_suffix 结尾的文件，返回重命名个数。"""
    old_suffix = normalize_suffix(old_suffix)
    new_suffix = normalize_suffix(new_suffix)

    if not os.path.isdir(directory):
        raise NotADirectoryError("目录不存在或不是目录: %s" % directory)

    renamed = 0
    try:
        entries = sorted(os.listdir(directory))
    except OSError as exc:
        raise OSError("无法读取目录 %s: %s" % (directory, exc))

    for name in entries:
        if not name.endswith(old_suffix):
            continue

        src = os.path.join(directory, name)
        # 只处理文件（含指向文件的符号链接），跳过目录
        if os.path.isdir(src) and not os.path.islink(src):
            continue
        if not os.path.isfile(src):
            continue

        new_name = name[: len(name) - len(old_suffix)] + new_suffix
        if new_name == name:
            # 新旧后缀相同，无需改动
            continue

        dst = os.path.join(directory, new_name)

        # 目标已存在时不覆盖，避免丢数据
        if os.path.exists(dst) or os.path.islink(dst):
            if os.path.exists(src) and os.path.samefile(src, dst):
                continue  # 同一个文件（大小写不敏感的文件系统上可能出现）
            print(
                "跳过 %s：目标文件 %s 已存在" % (name, new_name),
                file=sys.stderr,
            )
            continue

        try:
            os.rename(src, dst)
        except OSError as exc:
            print("重命名失败 %s -> %s: %s" % (name, new_name, exc), file=sys.stderr)
            continue

        renamed += 1

    return renamed


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="把目录下（不递归）以旧后缀结尾的文件改成新后缀，并打印重命名个数。"
    )
    parser.add_argument("directory", help="要处理的目录（不递归子目录）")
    parser.add_argument("old_suffix", help="旧后缀，例如 .txt")
    parser.add_argument("new_suffix", help="新后缀，例如 .md")
    args = parser.parse_args(argv)

    try:
        count = rename_extensions(args.directory, args.old_suffix, args.new_suffix)
    except (ValueError, OSError, NotADirectoryError) as exc:
        print("错误: %s" % exc, file=sys.stderr)
        return 1

    print(count)
    return 0


if __name__ == "__main__":
    sys.exit(main())
