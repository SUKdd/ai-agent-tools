"""罗马数字转整数。

只使用标准库（实际上不需要任何 import），对外提供 :func:`roman_to_int`。
"""

# 单个罗马数字符号对应的数值
_VALUES = {
    "I": 1,
    "V": 5,
    "X": 10,
    "L": 50,
    "C": 100,
    "D": 500,
    "M": 1000,
}

__all__ = ["roman_to_int", "int_to_roman", "is_valid_roman"]


def roman_to_int(s):
    """把罗马数字字符串转换成整数。

    参数:
        s: 罗马数字字符串，只允许出现 ``I V X L C D M``，大小写均可
           （例如 ``"mcmxciv"`` 与 ``"MCMXCIV"`` 等价）。

    返回:
        对应的整数值，例如 ``"MCMXCIV"`` -> ``1994``。

    异常:
        TypeError: ``s`` 不是字符串。
        ValueError: ``s`` 为空串（或只含空白），或含有非法字符。

    规则说明:
        采用通用的“小数在大数左边则相减”的读法，因此 ``"IV"`` = 4、
        ``"IX"`` = 9、``"XL"`` = 40、``"XC"`` = 90、``"CD"`` = 400、
        ``"CM"`` = 900，其余情况逐位相加。
    """
    if not isinstance(s, str):
        raise TypeError(
            "roman_to_int() 需要 str 类型的参数，收到的是 %s"
            % type(s).__name__
        )

    text = s.strip().upper()
    if not text:
        raise ValueError("罗马数字字符串不能为空")

    total = 0
    prev = 0
    # 从右往左扫描：若当前位小于右侧已处理的位，则做减法，否则做加法
    for ch in reversed(text):
        try:
            value = _VALUES[ch]
        except KeyError:
            raise ValueError("非法的罗马数字字符: %r（输入: %r）" % (ch, s))
        if value < prev:
            total -= value
        else:
            total += value
            prev = value
    return total


def int_to_roman(num):
    """把 1..3999 的整数转换成标准（规范写法）的罗马数字字符串。

    主要用于校验/往返测试，非题目强制要求。
    """
    if not isinstance(num, int) or isinstance(num, bool):
        raise TypeError("int_to_roman() 需要 int 类型的参数")
    if not 1 <= num <= 3999:
        raise ValueError("数值超出罗马数字表示范围 (1-3999): %r" % (num,))

    table = (
        (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
        (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
        (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
    )
    out = []
    for value, symbol in table:
        while num >= value:
            out.append(symbol)
            num -= value
    return "".join(out)


def is_valid_roman(s):
    """判断 ``s`` 是否为规范的罗马数字写法（1-3999）。

    比 :func:`roman_to_int` 更严格：``"IIII"``、``"VX"`` 之类虽然能被解析，
    但不是规范写法，这里返回 ``False``。
    """
    if not isinstance(s, str):
        return False
    text = s.strip().upper()
    if not text:
        return False
    if any(ch not in _VALUES for ch in text):
        return False
    try:
        return int_to_roman(roman_to_int(text)) == text
    except ValueError:
        return False


if __name__ == "__main__":  # pragma: no cover - 简单的手工演示
    for sample in ("III", "IV", "IX", "LVIII", "MCMXCIV", "mmxxiv"):
        print("%-8s -> %d" % (sample, roman_to_int(sample)))
