#!/usr/bin/env python3
"""打印文件字节内容的 MD5（32 位小写十六进制）。

用法：
    python md5sum.py <文件> [<文件> ...]
"""

import hashlib
import sys

CHUNK_SIZE = 1024 * 1024  # 1 MiB，分块读取以支持大文件


def md5sum(path):
    """返回 path 文件内容的 MD5 摘要（32 位小写十六进制字符串）。"""
    digest = hashlib.md5()
    with open(path, "rb") as fp:
        for chunk in iter(lambda: fp.read(CHUNK_SIZE), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main(argv):
    if len(argv) < 2:
        sys.stderr.write("用法: python md5sum.py <文件> [<文件> ...]\n")
        return 2

    status = 0
    for path in argv[1:]:
        try:
            print(md5sum(path))
        except OSError as exc:
            sys.stderr.write(
                "md5sum.py: {0}: {1}\n".format(path, exc.strerror or exc)
            )
            status = 1
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv))
