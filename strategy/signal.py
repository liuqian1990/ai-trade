"""交易信号数据类"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from chan_engine.enums import BSPointType


@dataclass
class CSignal:
    """交易信号"""
    symbol: str
    bsp_type: BSPointType       # 买卖点类型
    price: float                # 信号价格
    direction: str = ""         # long/short
    confidence: float = 0.0     # 置信度 0-1
    energy_score: float = 0.0   # 趋势能量评分
    timestamp: int = 0          # 信号时间戳
    timeframe: str = "1h"       # 时间周期
    market_regime: str = ""     # 市场状态
    metadata: dict = field(default_factory=dict)

    @property
    def is_buy(self) -> bool:
        return self.bsp_type.is_buy

    @property
    def is_long(self) -> bool:
        return self.direction == "long"
