"""缠论分析器 — 连接完整流水线的编排器"""

from __future__ import annotations

from dataclasses import dataclass, field

from chan_engine.bsp.bs_point import CBSPoint
from chan_engine.bsp.bs_point_list import CBSPointList
from chan_engine.divergence.divergence import CDivergence
from chan_engine.divergence.divergence_detector import CDivergenceDetector
from chan_engine.enums import Direction
from chan_engine.fractal.fractal import CFractal
from chan_engine.fractal.fractal_detector import CFractalDetector
from chan_engine.kline.kline_manager import CKLineManager
from chan_engine.kline.raw_kline import CKLineUnit
from chan_engine.pivot.pivot import CPivot
from chan_engine.pivot.pivot_config import CPivotConfig
from chan_engine.pivot.pivot_list import CPivotList
from chan_engine.segment.segment import CSegment
from chan_engine.segment.segment_list import CSegmentList
from chan_engine.stroke.stroke import CStroke
from chan_engine.stroke.stroke_config import CStrokeConfig
from chan_engine.stroke.stroke_list import CStrokeList
from chan_engine.trend.trend_classifier import CTrendClassifier
from chan_engine.trend.trend_type import CTrend
from chan_engine.types import ChanConfig


@dataclass
class CChanResult:
    """缠论分析结果快照"""
    merged_count: int = 0
    fractals: list = field(default_factory=list)
    strokes: list = field(default_factory=list)
    segments: list = field(default_factory=list)
    pivots: list = field(default_factory=list)
    trend: CTrend | None = None
    divergences: list = field(default_factory=list)
    bs_points: list = field(default_factory=list)


class CChanAnalyzer:
    """缠论分析器 — 连接完整流水线

    流水线: 原始K线 → 包含合并 → 分型识别 → 笔 → 线段 → 中枢 → 走势 → 背驰 → 买卖点

    支持两种模式:
    1. 增量: process_kline() 逐根处理
    2. 批量: process_batch() 一次性处理
    """

    def __init__(self, config: ChanConfig | None = None) -> None:
        self._config = config or ChanConfig()
        self._kline_mgr = CKLineManager()
        self._fractal_det = CFractalDetector()
        self._stroke_list = CStrokeList(CStrokeConfig(
            strict=self._config.stroke_strict,
            min_klines=self._config.stroke_min_klines,
            allow_sub_peak=self._config.stroke_allow_sub_peak,
        ))
        self._segment_list = CSegmentList()
        self._pivot_list = CPivotList(CPivotConfig(
            min_strokes=3,
        ))
        self._trend_classifier = CTrendClassifier()
        self._divergence_det = CDivergenceDetector(
            threshold=self._config.divergence_rate,
        )
        self._bsp_list = CBSPointList()

        self._close_prices: list[float] = []
        self._trend: CTrend | None = None

    @property
    def merged_klines(self):
        return self._kline_mgr.merged_klines

    @property
    def fractals(self):
        return self._fractal_det.fractals

    @property
    def strokes(self):
        return self._stroke_list.strokes

    @property
    def segments(self):
        return self._segment_list.segments

    @property
    def pivots(self):
        return self._pivot_list.pivots

    @property
    def trend(self):
        return self._trend

    @property
    def divergences(self):
        return self._divergence_det.divergences

    @property
    def bs_points(self):
        return self._bsp_list.points

    def process_kline(self, kline: CKLineUnit) -> CChanResult:
        """增量处理一根K线 — 完整流水线

        Returns:
            当前分析结果快照
        """
        # 1. K线包含合并
        self._kline_mgr.process_new_kline(kline)
        self._close_prices.append(kline.close)

        # 2. 分型识别 (增量)
        self._fractal_det.detect_incremental(self._kline_mgr.merged_klines)

        # 3. 笔检测 (从分型列表)
        self._rebuild_strokes()

        # 4-7. 定期重新计算 (笔变化时)
        if len(self._stroke_list.strokes) >= 3:
            self._segment_list.detect(self._stroke_list.strokes)
            self._pivot_list.detect(self._stroke_list.strokes)
            self._trend = self._trend_classifier.classify(self._pivot_list.pivots)
            self._divergence_det.detect(self._stroke_list.strokes, self._close_prices)
            self._bsp_list.detect(
                self._trend,
                self._pivot_list.pivots,
                self._divergence_det.divergences,
                self._stroke_list.strokes,
                self._fractal_det.fractals,
            )

        return self._snapshot()

    def process_batch(self, klines: list[CKLineUnit]) -> CChanResult:
        """批量处理多根K线"""
        for k in klines:
            self.process_kline(k)
        return self._snapshot()

    def _rebuild_strokes(self) -> None:
        """从分型列表重建笔 (简化实现)"""
        fractals = self._fractal_det.fractals
        if len(fractals) < 2:
            return

        # 重新创建 stroke_list 并重建
        old_strokes = self._stroke_list.strokes
        if len(old_strokes) > 0 and len(fractals) <= len(old_strokes) + 1:
            return  # 没有新分型

        new_sl = CStrokeList(CStrokeConfig(
            strict=self._config.stroke_strict,
            min_klines=self._config.stroke_min_klines,
            allow_sub_peak=self._config.stroke_allow_sub_peak,
        ))
        for frac in fractals:
            new_sl.add_fractal(frac, raw_distance=self._config.stroke_min_klines)

        self._stroke_list = new_sl

    def _snapshot(self) -> CChanResult:
        """生成当前分析结果快照"""
        return CChanResult(
            merged_count=len(self._kline_mgr.merged_klines),
            fractals=list(self._fractal_det.fractals),
            strokes=list(self._stroke_list.strokes),
            segments=list(self._segment_list.segments),
            pivots=list(self._pivot_list.pivots),
            trend=self._trend,
            divergences=list(self._divergence_det.divergences),
            bs_points=list(self._bsp_list.points),
        )

    def state_at(self, i: int) -> CChanResult | None:
        """获取第 i 根原始K线处理后的状态快照

        用于 lookahead guard 验证: 必须与增量处理一致。
        需要重新从头处理前 i 根K线。
        """
        return None  # 完整实现需要缓存机制
