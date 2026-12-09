#!/usr/bin/env python3
"""在指定目录（不递归）下按文件内容查找重复文件。

用法:
    python find_dupes.py <目录>

输出:
    每组重复文件打印一行，组内文件名按字典序排列并用单个空格连接；
    只打印文件数大于 1 的组，多个组之间按「组内第一个文件名」升序排列。
"""

import hashlib
import os
import sys

CHUNK_SIZE = 1024 * 1024


def file_digest(path):
    """返回文件内容的 SHA-256 十六进制摘要；读取失败时返回 None。"""
    digest = hashlib.sha256()
    try:
        with open(path, "rb") as handle:
            while True:
                chunk = handle.read(CHUNK_SIZE)
                if not chunk:
                    break
                digest.update(chunk)
    except OSError:
        return None
    return digest.hexdigest()


def find_duplicate_groups(directory):
    """扫描目录（不递归），返回按内容分组的重复文件组列表。

    每个组是文件名字典序排列的列表，组之间按组内第一个文件名升序排列。
    """
    # 先按大小分桶，避免对不可能重复的文件做哈希
    by_size = {}
    try:
        entries = os.listdir(directory)
    except OSError as exc:
        raise SystemExit("无法读取目录 %r: %s" % (directory, exc))

    for name in entries:
        path = os.path.join(directory, name)
        if not os.path.isfile(path):
            continue
        try:
            size = os.path.getsize(path)
        except OSError:
            continue
        by_size.setdefault(size, []).append(name)

    groups = []
    for names in by_size.values():
        if len(names) < 2:
            continue
        by_digest = {}
        for name in names:
            digest = file_digest(os.path.join(directory, name))
            if digest is None:
                continue
            by_digest.setdefault(digest, []).append(name)
        for same in by_digest.values():
            if len(same) > 1:
                groups.append(sorted(same))

    groups.sort(key=lambda group: group[0])
    return groups


def main(argv):
    if len(argv) != 2:
        sys.stderr.write("用法: python find_dupes.py <目录>\n")
        return 2

    directory = argv[1]
    if not os.path.isdir(directory):
        sys.stderr.write("错误: %r 不是一个目录\n" % (directory))
        return 1

    for group in find_duplicate_groups(directory):
        sys.stdout.write(" ".join(group) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
