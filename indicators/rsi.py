"""RSI 计算 — 相对强弱指标纯函数"""


def rsi(close: list[float], period: int = 14) -> list[float]:
    """计算 RSI (Relative Strength Index)

    使用 Wilder 平滑法:
    - 首次 avg_gain/avg_loss = SMA(period)
    - 之后递推: avg = (prev_avg * (period-1) + current) / period

    Returns:
        RSI 序列, 前 period 个值填 NaN
    """
    nan = float("nan")
    length = len(close)
    result: list[float] = [nan] * length
    if length < period + 1:
        return result

    gains: list[float] = []
    losses: list[float] = []
    for i in range(1, length):
        change = close[i] - close[i - 1]
        gains.append(max(change, 0.0))
        losses.append(max(-change, 0.0))

    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period

    if avg_loss == 0:
        result[period] = 100.0
    else:
        rs = avg_gain / avg_loss
        result[period] = 100.0 - 100.0 / (1.0 + rs)

    for i in range(period, len(gains)):
        avg_gain = (avg_gain * (period - 1) + gains[i]) / period
        avg_loss = (avg_loss * (period - 1) + losses[i]) / period
        if avg_loss == 0:
            result[i + 1] = 100.0
        else:
            rs = avg_gain / avg_loss
            result[i + 1] = 100.0 - 100.0 / (1.0 + rs)

    return result
