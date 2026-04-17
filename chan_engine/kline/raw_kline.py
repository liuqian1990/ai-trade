"""原始K线数据单元"""

from dataclasses import dataclass


@dataclass(frozen=True)
class CKLineUnit:
    """单根原始K线 — 来自交易所的OHLCV数据"""
    timestamp: int       # 开盘时间戳 (毫秒)
    open: float
    high: float
    low: float
    close: float
    volume: float = 0.0

    @property
    def is_bullish(self) -> bool:
        """阳线"""
        return self.close >= self.open

    @property
    def body(self) -> float:
        """实体大小"""
        return abs(self.close - self.open)

    @property
    def upper_shadow(self) -> float:
        """上影线"""
        return self.high - max(self.open, self.close)

    @property
    def lower_shadow(self) -> float:
        """下影线"""
        return min(self.open, self.close) - self.low
