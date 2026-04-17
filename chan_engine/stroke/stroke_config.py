"""笔配置参数"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class CStrokeConfig:
    """笔检测配置

    Attributes:
        strict: 严格笔模式 — 顶底分型间至少有1根独立合并K线
        min_klines: 新笔模式 — 顶底分型间至少间隔的原始K线数
        allow_sub_peak: 是否允许次高点/次低点成笔
    """
    strict: bool = True
    min_klines: int = 5
    allow_sub_peak: bool = False
