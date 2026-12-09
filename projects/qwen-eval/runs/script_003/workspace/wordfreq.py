#!/usr/bin/env python3
"""统计文本文件中出现频率最高的单词。

用法:
    python wordfreq.py <文件路径>

规则:
    * 按空白切分单词;
    * 每个词去掉首尾标点 (.,!?"'()[]{};:-) 并转小写;
    * 统计词频, 打印前 3 个高频词, 每行 "词 次数";
    * 排序: 次数从多到少, 次数相同按词升序;
    * 不同词不足 3 个时, 有多少打印多少。
"""

import sys
from collections import Counter

# 需要去掉的首尾标点
PUNCTUATION = ".,!?\"'()[]{};:-"

# 打印的高频词个数
TOP_N = 3


def count_words(text):
    """把文本切分成单词并统计词频, 返回 Counter。"""
    counter = Counter()
    for token in text.split():
        word = token.strip(PUNCTUATION).lower()
        if word:  # 全是标点的 token 去掉后为空, 不计入
            counter[word] += 1
    return counter


def top_words(counter, n=TOP_N):
    """按 (次数降序, 词升序) 排序, 返回前 n 个 (词, 次数)。"""
    ordered = sorted(counter.items(), key=lambda item: (-item[1], item[0]))
    return ordered[:n]


def main(argv):
    if len(argv) != 2:
        sys.stderr.write("用法: python wordfreq.py <文件路径>\n")
        return 2

    path = argv[1]
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError as exc:
        sys.stderr.write("无法读取文件 %s: %s\n" % (path, exc))
        return 1

    for word, count in top_words(count_words(text)):
        print("%s %d" % (word, count))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
