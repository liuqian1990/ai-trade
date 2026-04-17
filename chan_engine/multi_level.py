"""多周期分析器 — 多个独立 CChanAnalyzer 实例"""

from __future__ import annotations

from chan_engine.analyzer import CChanAnalyzer
from chan_engine.enums import TimeFrame
from chan_engine.kline.raw_kline import CKLineUnit
from chan_engine.types import ChanConfig


class CMultiLevelAnalyzer:
    """多周期分析器 — 管理多个时间级别的分析器

    V1: 只做 1H (趋势) + 15m (入场)
    """

    def __init__(self, levels: list[TimeFrame] | None = None) -> None:
        self._levels = levels or [TimeFrame.H1, TimeFrame.M15]
        self._analyzers: dict[TimeFrame, CChanAnalyzer] = {
            tf: CChanAnalyzer() for tf in self._levels
        }
        self._buffers: dict[TimeFrame, list[CKLineUnit]] = {
            tf: [] for tf in self._levels
        }

    def get_analyzer(self, timeframe: TimeFrame) -> CChanAnalyzer:
        """获取指定时间级别的分析器"""
        return self._analyzers[timeframe]

    def process_kline(self, timeframe: TimeFrame, kline: CKLineUnit):
        """向指定时间级别送入K线"""
        self._analyzers[timeframe].process_kline(kline)
