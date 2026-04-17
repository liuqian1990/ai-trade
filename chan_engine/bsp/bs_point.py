"""买卖点数据结构"""

from __future__ import annotations

from dataclasses import dataclass, field

from chan_engine.enums import BSPointType
from chan_engine.divergence.divergence import CDivergence
from chan_engine.fractal.fractal import CFractal
from chan_engine.pivot.pivot import CPivot


@dataclass
class CBSPoint:
    """买卖点 — 缠论三类买点+三类卖点

    一买: 下跌趋势末尾 + 底背驰
    二买: 一买后回调，低点 >= 一买低点
    三买: 突破中枢后回调，回调低点 > ZG
    一卖: 上涨趋势末尾 + 顶背驰
    二卖: 一卖后反弹，高点 <= 一卖高点
    三卖: 跌破中枢后反弹，反弹高点 < ZD
    """
    bsp_type: BSPointType
    price: float
    fractal: CFractal | None = None
    pivot: CPivot | None = None
    divergence: CDivergence | None = None
    index: int = 0

    @property
    def is_buy(self) -> bool:
        return self.bsp_type.is_buy

    @property
    def is_sell(self) -> bool:
        return self.bsp_type.is_sell
