"""走势类型数据结构"""

from __future__ import annotations

from dataclasses import dataclass, field

from chan_engine.enums import TrendType
from chan_engine.pivot.pivot import CPivot


@dataclass
class CTrend:
    """走势 — 由中枢序列确定的趋势类型

    1个中枢 = 盘整
    2+中枢递增(高点/低点都升高) = 上涨趋势
    2+中枢递减(高点/低点都降低) = 下跌趋势
    """
    trend_type: TrendType
    pivots: list[CPivot] = field(default_factory=list)
    index: int = 0

    @property
    def is_consolidation(self) -> bool:
        return self.trend_type == TrendType.CONSOLIDATION

    @property
    def is_uptrend(self) -> bool:
        return self.trend_type == TrendType.UPTREND

    @property
    def is_downtrend(self) -> bool:
        return self.trend_type == TrendType.DOWNTREND

    @property
    def start_price(self) -> float:
        if not self.pivots:
            return 0.0
        return self.pivots[0].dd

    @property
    def end_price(self) -> float:
        if not self.pivots:
            return 0.0
        return self.pivots[-1].gg
