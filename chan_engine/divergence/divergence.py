"""背驰数据结构"""

from __future__ import annotations

from dataclasses import dataclass

from chan_engine.enums import DivergenceType
from chan_engine.stroke.stroke import CStroke


@dataclass
class CDivergence:
    """背驰 — 两段同向走势的 MACD 面积比较

    area2/area1 < threshold → 背驰
    """
    divergence_type: DivergenceType
    ratio: float             # area2 / area1
    stroke1: CStroke | None = None   # 第一段笔
    stroke2: CStroke | None = None   # 第二段笔
    area1: float = 0.0      # 第一段 MACD 面积
    area2: float = 0.0      # 第二段 MACD 面积

    @property
    def is_top_divergence(self) -> bool:
        return self.divergence_type == DivergenceType.TOP

    @property
    def is_bottom_divergence(self) -> bool:
        return self.divergence_type == DivergenceType.BOTTOM
