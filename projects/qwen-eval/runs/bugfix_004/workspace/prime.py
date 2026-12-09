def is_prime(n):
    """判断 n 是否为质数：是返回 True，否则返回 False。

    0、1 以及所有负数都不是质数。
    """
    if n < 2:
        return False
    if n < 4:  # 2 和 3 是质数
        return True
    if n % 2 == 0:
        return False
    i = 3
    while i * i <= n:
        if n % i == 0:
            return False
        i += 2
    return True
