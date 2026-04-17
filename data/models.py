"""数据模型 — Kline / ChanResult / Trade"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class KlineRow:
    """K线数据行"""
    symbol: str
    timeframe: str
    timestamp: int          # 开盘时间戳 (ms)
    open: float
    high: float
    low: float
    close: float
    volume: float = 0.0

    @property
    def datetime(self) -> datetime:
        return datetime.fromtimestamp(self.timestamp / 1000)


@dataclass
class ChanResultRow:
    """缠论分析结果行"""
    symbol: str
    timeframe: str
    timestamp: int
    result_type: str        # fractal/stroke/segment/pivot/divergence/bsp
    result_data: str        # JSON string
    created_at: str = ""


@dataclass
class TradeRow:
    """交易记录行"""
    id: int = 0
    symbol: str = ""
    side: str = ""          # buy/sell
    price: float = 0.0
    amount: float = 0.0
    cost: float = 0.0
    fee: float = 0.0
    pnl: float = 0.0
    signal_type: str = ""   # 1b/2b/3b/1s/2s/3s
    strategy: str = ""
    timestamp: int = 0
    stop_loss: float = 0.0
    take_profit: float = 0.0
