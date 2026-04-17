"""分型数据结构 — 顶底分型"""

from __future__ import annotations

from dataclasses import dataclass, field

from chan_engine.enums import FractalType
from chan_engine.kline.merged_kline import CMergedKLine


@dataclass
class CFractal:
    """分型 — 由三根合并K线的位置关系确定

    顶分型: 中间K线的高点和低点都高于左右两侧
    底分型: 中间K线的高点和低点都低于左右两侧
    """
    fractal_type: FractalType
    kline_idx: int                      # 中间K线在 merged_klines 中的索引
    price: float                        # 分型价格 (顶=high, 底=low)
    left: CMergedKLine | None = None    # 左侧K线引用
    mid: CMergedKLine | None = None     # 中间K线引用
    right: CMergedKLine | None = None   # 右侧K线引用

    @property
    def is_top(self) -> bool:
        return self.fractal_type == FractalType.TOP

    @property
    def is_bottom(self) -> bool:
        return self.fractal_type == FractalType.BOTTOM
