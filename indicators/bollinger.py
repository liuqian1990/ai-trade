"""布林带计算 — Upper / Middle / Lower 纯函数"""

import math


def bollinger(
    close: list[float],
    period: int = 20,
    std_dev: float = 2.0,
) -> tuple[list[float], list[float], list[float]]:
    """计算布林带 (Bollinger Bands)

    Returns:
        (upper, middle, lower)
        - middle = SMA(close, period)
        - upper  = middle + std_dev * 标准差
        - lower  = middle - std_dev * 标准差
    """
    nan = float("nan")
    length = len(close)
    upper: list[float] = [nan] * length
    middle: list[float] = [nan] * length
    lower: list[float] = [nan] * length

    if length < period:
        return upper, middle, lower

    window_sum = sum(close[:period])
    window_sq_sum = sum(x * x for x in close[:period])

    def _std(s: float, sq: float, n: int) -> float:
        variance = sq / n - (s / n) ** 2
        return math.sqrt(max(variance, 0.0))

    mid = window_sum / period
    sd = _std(window_sum, window_sq_sum, period)
    middle[period - 1] = mid
    upper[period - 1] = mid + std_dev * sd
    lower[period - 1] = mid - std_dev * sd

    for i in range(period, length):
        old = close[i - period]
        new = close[i]
        window_sum += new - old
        window_sq_sum += new * new - old * old
        mid = window_sum / period
        sd = _std(window_sum, window_sq_sum, period)
        middle[i] = mid
        upper[i] = mid + std_dev * sd
        lower[i] = mid - std_dev * sd

    return upper, middle, lower
