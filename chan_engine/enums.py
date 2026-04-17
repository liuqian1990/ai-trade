"""缠论核心引擎 — 枚举定义"""

from enum import Enum


class Direction(Enum):
    """方向"""
    UP = "up"
    DOWN = "down"


class FractalType(Enum):
    """分型类型"""
    TOP = "top"         # 顶分型
    BOTTOM = "bottom"   # 底分型


class TrendType(Enum):
    """走势类型"""
    CONSOLIDATION = "consolidation"  # 盘整
    UPTREND = "uptrend"              # 上涨趋势
    DOWNTREND = "downtrend"          # 下跌趋势


class BSPointType(Enum):
    """买卖点类型"""
    FIRST_BUY = "1b"     # 一买
    SECOND_BUY = "2b"    # 二买
    THIRD_BUY = "3b"     # 三买
    FIRST_SELL = "1s"    # 一卖
    SECOND_SELL = "2s"   # 二卖
    THIRD_SELL = "3s"    # 三卖

    @property
    def is_buy(self) -> bool:
        return self in (BSPointType.FIRST_BUY, BSPointType.SECOND_BUY, BSPointType.THIRD_BUY)

    @property
    def is_sell(self) -> bool:
        return self in (BSPointType.FIRST_SELL, BSPointType.SECOND_SELL, BSPointType.THIRD_SELL)


class DivergenceType(Enum):
    """背驰类型"""
    TOP = "top"          # 顶背驰
    BOTTOM = "bottom"    # 底背驰


class TimeFrame(Enum):
    """时间周期"""
    M1 = "1m"
    M5 = "5m"
    M15 = "15m"
    H1 = "1h"
    H4 = "4h"
    D1 = "1d"
