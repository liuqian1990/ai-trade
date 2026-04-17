"""移动平均线计算 — SMA / EMA 纯函数"""


def sma(data: list[float], period: int) -> list[float]:
    """简单移动平均 (Simple Moving Average)

    前 period-1 个值填 NaN。
    """
    nan = float("nan")
    result: list[float] = [nan] * len(data)
    if len(data) < period:
        return result
    window_sum = sum(data[:period])
    result[period - 1] = window_sum / period
    for i in range(period, len(data)):
        window_sum += data[i] - data[i - period]
        result[i] = window_sum / period
    return result


def ema(data: list[float], period: int) -> list[float]:
    """指数移动平均 (Exponential Moving Average)

    用首 period 个值的 SMA 作为初始值，之后递推。
    前 period-1 个值填 NaN。
    平滑系数: k = 2 / (period + 1)
    """
    nan = float("nan")
    result: list[float] = [nan] * len(data)
    if len(data) < period:
        return result

    k = 2.0 / (period + 1)
    initial = sum(data[:period]) / period
    result[period - 1] = initial

    for i in range(period, len(data)):
        result[i] = data[i] * k + result[i - 1] * (1 - k)
    return result
