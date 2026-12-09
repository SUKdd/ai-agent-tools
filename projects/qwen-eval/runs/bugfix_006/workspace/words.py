def reverse_words(s):
    """按单词倒序返回，单词内部字符顺序不变，单词间用单个空格连接。

    空串（或只含空白字符的串）返回空串。
    """
    if not s:
        return ""
    return " ".join(s.split()[::-1])
