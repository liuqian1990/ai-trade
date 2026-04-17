"""ATR 计算 — 真实波动幅度纯函数"""


def atr(
    high: list[float],
    low: list[float],
    close: list[float],
    period: int = 14,
) -> list[float]:
    """计算 ATR (Average True Range)

    TR = max(high-low, |high-prev_close|, |low-prev_close|)
    ATR = Wilder 平滑 (类似 EMA 递推)

    Returns:
        ATR 序列, 前 period 个值填 NaN
    """
    nan = float("nan")
    length = len(close)
    if length < 2:
        return [nan] * length

    tr: list[float] = [nan]
    for i in range(1, length):
        tr.append(max(
            high[i] - low[i],
            abs(high[i] - close[i - 1]),
            abs(low[i] - close[i - 1]),
        ))

    result: list[float] = [nan] * length
    if len(tr) < period + 1:
        return result

    window = tr[1 : period + 1]
    result[period] = sum(window) / period

    for i in range(period + 1, length):
        result[i] = (result[i - 1] * (period - 1) + tr[i]) / period

    return result
