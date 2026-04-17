"""中枢配置参数"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class CPivotConfig:
    """中枢检测配置"""
    min_strokes: int = 3  # 中枢最少由3笔重叠构成
