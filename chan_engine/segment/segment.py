"""线段数据结构"""

from __future__ import annotations

from dataclasses import dataclass

from chan_engine.enums import Direction
from chan_engine.stroke.stroke import CStroke


@dataclass
class CSegment:
    """线段 — 由至少3笔构成的价格走势

    线段的确认: 特征序列中出现分型破坏
    """
    direction: Direction
    start: CStroke       # 起始笔
    end: CStroke         # 结束笔
    index: int = 0       # 线段序号

    @property
    def start_price(self) -> float:
        return self.start.start_price

    @property
    def end_price(self) -> float:
        return self.end.end_price

    @property
    def high(self) -> float:
        return max(self.start.high, self.end.high)

    @property
    def low(self) -> float:
        return min(self.start.low, self.end.low)

    @property
    def stroke_count(self) -> int:
        """包含的笔数"""
        return self.end.index - self.start.index + 1

    @property
    def is_up(self) -> bool:
        return self.direction == Direction.UP
