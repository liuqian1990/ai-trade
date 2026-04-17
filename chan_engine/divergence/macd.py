"""MACD 计算 — 缠论引擎内置版本

与 indicators/macd.py 独立, 这里用于背驰检测的面积计算。
"""

from __future__ import annotations


def _ema(data: list[float], period: int) -> list[float]:
    """EMA 计算"""
    nan = float("nan")
    result: list[float] = [nan] * len(data)
    if len(data) < period:
        return result
    k = 2.0 / (period + 1)
    result[period - 1] = sum(data[:period]) / period
    for i in range(period, len(data)):
        result[i] = data[i] * k + result[i - 1] * (1 - k)
    return result


def calc_macd(
    close: list[float],
    fast: int = 12,
    slow: int = 26,
    signal: int = 9,
) -> tuple[list[float], list[float], list[float]]:
    """计算 MACD

    Returns:
        (dif, dea, histogram)
    """
    ema_f = _ema(close, fast)
    ema_s = _ema(close, slow)
    nan = float("nan")
    length = len(close)

    dif: list[float] = []
    for i in range(length):
        f, s = ema_f[i], ema_s[i]
        dif.append(f - s if f == f and s == s else nan)

    dea = _ema(dif, signal)

    hist: list[float] = []
    for i in range(length):
        d, e = dif[i], dea[i]
        hist.append((d - e) * 2 if d == d and e == e else nan)

    return dif, dea, hist


def calc_macd_area(histogram: list[float], start: int, end: int) -> float:
    """计算 MACD 柱状图面积 (绝对值之和)

    用于背驰检测: 比较两段同方向的 MACD 面积。
    """
    total = 0.0
    for i in range(start, min(end + 1, len(histogram))):
        val = histogram[i]
        if val == val:  # not NaN
            total += abs(val)
    return total
