"""回文判断工具。

只提供一个公开函数 :func:`is_palindrome`：忽略大小写、只保留字母和数字，
判断剩下的字符序列是否为回文。
"""

__all__ = ["is_palindrome"]


def is_palindrome(s):
    """判断字符串 ``s`` 是否为回文。

    规则：
        * 忽略大小写（统一转成小写比较）。
        * 只保留字母和数字字符，其余字符（空格、标点、符号等）全部忽略。
        * 空串，或过滤后为空串时，返回 ``True``。

    参数:
        s: 待判断的字符串。若传入 ``None`` 视为空串处理（返回 ``True``）；
           其他非字符串对象会先转成字符串再处理。

    返回:
        bool: 过滤后的字符序列是回文则返回 ``True``，否则返回 ``False``。

    示例:
        >>> is_palindrome("A man, a plan, a canal: Panama")
        True
        >>> is_palindrome("race a car")
        False
        >>> is_palindrome("")
        True
    """
    if s is None:
        return True

    if not isinstance(s, str):
        s = str(s)

    cleaned = [ch for ch in s.lower() if ch.isalnum()]

    # 过滤后为空（包括原本就是空串）视为回文
    if not cleaned:
        return True

    left, right = 0, len(cleaned) - 1
    while left < right:
        if cleaned[left] != cleaned[right]:
            return False
        left += 1
        right -= 1
    return True


if __name__ == "__main__":
    cases = [
        ("A man, a plan, a canal: Panama", True),
        ("race a car", False),
        ("", True),
        ("   ", True),
        ("!!!", True),
        ("0P", False),
        ("ab1221ba", True),
        ("ab12ba", False),
        ("No 'x' in Nixon", True),
        ("上海自来水来自海上", True),
    ]
    for text, expected in cases:
        result = is_palindrome(text)
        flag = "OK " if result == expected else "FAIL"
        print(f"{flag} is_palindrome({text!r}) -> {result} (expected {expected})")
