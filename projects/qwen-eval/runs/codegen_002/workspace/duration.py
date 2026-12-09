"""把时长字符串解析成秒数。

支持的写法（大小写不敏感，可任意组合，片段之间可以有空格）::

    parse_duration("1h30m")     -> 5400
    parse_duration("1h15m30s")  -> 4530
    parse_duration("2d")        -> 172800
    parse_duration("1H 30M")    -> 5400
    parse_duration("30")        -> 30      # 整个字符串都是纯数字时按秒算
    parse_duration("   ")       -> 0       # 空字符串 / 只有空白

无法识别的输入（例如 ``"abc"``、``"1h30"`` 这种单位混合写法里出现无单位
数字的情况）会抛出 :class:`ValueError`。
"""

from __future__ import annotations

import re
from typing import Union

__all__ = ["parse_duration", "UNIT_SECONDS"]

#: 各单位对应的秒数
UNIT_SECONDS = {
    "d": 86400,
    "h": 3600,
    "m": 60,
    "s": 1,
}

# 一个「数字 + 单位」片段，允许数字与单位之间、片段与片段之间有空白。
_COMPONENT_RE = re.compile(r"(\d+)\s*([dhms])", re.IGNORECASE)

# 组合写法：一个或多个片段，且必须完整覆盖整个字符串。
_COMBINED_RE = re.compile(
    r"(?:\d+\s*[dhms]\s*)+",
    re.IGNORECASE,
)

# 纯数字（整个字符串都是数字时才按秒处理）
_DIGITS_RE = re.compile(r"\d+")


def parse_duration(text: Union[str, int, float]) -> int:
    """把时长字符串换算成秒数。

    :param text: 时长文本，例如 ``"1h30m"``；整个字符串都是纯数字时按秒算，
        例如 ``"30"``。为方便调用，直接传入 :class:`int` / :class:`float`
        时也按秒处理。
    :returns: 换算后的秒数（非负整数）。
    :raises ValueError: 输入无法识别时抛出。
    :raises TypeError: 输入既不是字符串也不是数字时抛出。
    """
    if isinstance(text, bool):  # bool 是 int 的子类，但不该被当成时长
        raise TypeError(f"unsupported type for duration: {type(text).__name__}")
    if isinstance(text, (int, float)):
        return int(text)
    if not isinstance(text, str):
        raise TypeError(f"unsupported type for duration: {type(text).__name__}")

    stripped = text.strip()

    # 空字符串或只有空白 -> 0
    if not stripped:
        return 0

    # 整个字符串都是纯数字 -> 按秒算
    if _DIGITS_RE.fullmatch(stripped):
        return int(stripped)

    # 单位组合写法：必须整体匹配，避免 "1h30"、"1h30x"、"30m1" 被部分接受
    if _COMBINED_RE.fullmatch(stripped) is None:
        raise ValueError(f"invalid duration: {text!r}")

    total = 0
    for value, unit in _COMPONENT_RE.findall(stripped):
        total += int(value) * UNIT_SECONDS[unit.lower()]

    return total


if __name__ == "__main__":  # pragma: no cover - 手动快速演示
    for sample in ["1h30m", "1h15m30s", "2d", "30", "", "  ", "45s", "1H 30M", "0s"]:
        print(f"{sample!r:>12} -> {parse_duration(sample)}")
    for bad in ["abc", "1h30", "h", "-5", "1.5h", "30m1", "1h30x", None]:
        try:
            parse_duration(bad)
        except (ValueError, TypeError) as exc:
            print(f"{bad!r:>12} -> {type(exc).__name__}: {exc}")
