"""MACD 计算 — DIF / DEA / Histogram 纯函数"""

from indicators.ma import ema


def macd(
    close: list[float],
    fast: int = 12,
    slow: int = 26,
    signal: int = 9,
) -> tuple[list[float], list[float], list[float]]:
    """计算 MACD 指标

    Returns:
        (dif, dea, histogram)
        - dif  = EMA(close, fast) - EMA(close, slow)
        - dea  = EMA(dif, signal)
        - histogram = (dif - dea) * 2
    """
    ema_fast = ema(close, fast)
    ema_slow = ema(close, slow)

    nan = float("nan")
    length = len(close)

    dif: list[float] = []
    for i in range(length):
        f, s = ema_fast[i], ema_slow[i]
        dif.append(f - s if f == f and s == s else nan)

    dea = ema(dif, signal)

    histogram: list[float] = []
    for i in range(length):
        d, e = dif[i], dea[i]
        histogram.append((d - e) * 2 if d == d and e == e else nan)

    return dif, dea, histogram
