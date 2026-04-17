"""笔数据结构"""

from __future__ import annotations

from dataclasses import dataclass

from chan_engine.enums import Direction
from chan_engine.fractal.fractal import CFractal


@dataclass
class CStroke:
    """笔 — 连接相邻顶底分型的价格线段

    向上笔: 底分型 → 顶分型
    向下笔: 顶分型 → 底分型
    """
    direction: Direction
    start: CFractal       # 起始分型
    end: CFractal         # 结束分型
    index: int = 0        # 笔序号

    @property
    def start_price(self) -> float:
        return self.start.price

    @property
    def end_price(self) -> float:
        return self.end.price

    @property
    def high(self) -> float:
        return max(self.start_price, self.end_price)

    @property
    def low(self) -> float:
        return min(self.start_price, self.end_price)

    @property
    def amplitude(self) -> float:
        """笔的振幅"""
        return abs(self.end_price - self.start_price)

    @property
    def is_up(self) -> bool:
        return self.direction == Direction.UP
