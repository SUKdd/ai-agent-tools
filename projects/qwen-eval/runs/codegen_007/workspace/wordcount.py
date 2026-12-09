"""简单的词频统计工具。"""

# 需要去掉的首尾标点符号
PUNCTUATION = ".,!?\"'()[]{};:-"


def word_count(text):
    """统计 text 中每个词出现的次数。

    处理规则：
    1. 按空白切分 text；
    2. 每个词去掉首尾的标点符号（``.,!?"'()[]{};:-``）；
    3. 转成小写；
    4. 去掉标点后为空的词直接跳过。

    :param text: 待统计的字符串（None 或空串视为没有有效词）。
    :return: dict，词 -> 出现次数；没有有效词时返回空 dict。
    """
    counts = {}

    if not text:
        return counts

    for raw_word in text.split():
        word = raw_word.strip(PUNCTUATION).lower()
        if not word:
            continue
        counts[word] = counts.get(word, 0) + 1

    return counts
