"""分型识别测试 — 顶底分型检测"""

import pytest

from chan_engine.enums import FractalType
from chan_engine.fractal.fractal import CFractal
from chan_engine.fractal.fractal_detector import CFractalDetector, detect_fractal
from chan_engine.kline.merged_kline import CMergedKLine


def mk(high: float, low: float) -> CMergedKLine:
    """快速创建合并K线"""
    return CMergedKLine(
        timestamp_start=0, timestamp_end=0,
        high=high, low=low, open=low, close=high,
    )


class TestDetectFractal:
    def test_top_fractal(self):
        """顶分型: 中间K线完全高于两侧"""
        left = mk(100, 90)
        mid = mk(110, 100)
        right = mk(105, 95)
        result = detect_fractal(left, mid, right, 1)
        assert result is not None
        assert result.fractal_type == FractalType.TOP
        assert result.price == 110
        assert result.kline_idx == 1

    def test_bottom_fractal(self):
        """底分型: 中间K线完全低于两侧"""
        left = mk(110, 100)
        mid = mk(95, 85)
        right = mk(105, 95)
        result = detect_fractal(left, mid, right, 1)
        assert result is not None
        assert result.fractal_type == FractalType.BOTTOM
        assert result.price == 85
        assert result.kline_idx == 1

    def test_no_fractal_monotone_up(self):
        """单调上升 → 无分型"""
        left = mk(100, 90)
        mid = mk(105, 95)
        right = mk(110, 100)
        result = detect_fractal(left, mid, right, 1)
        assert result is None

    def test_no_fractal_monotone_down(self):
        """单调下降 → 无分型"""
        left = mk(110, 100)
        mid = mk(105, 95)
        right = mk(100, 90)
        result = detect_fractal(left, mid, right, 1)
        assert result is None

    def test_no_fractal_partial_overlap(self):
        """部分重叠但不构成分型"""
        left = mk(105, 95)
        mid = mk(110, 90)
        right = mk(100, 85)
        # mid.high > both, but mid.low < left.low → not top
        result = detect_fractal(left, mid, right, 1)
        assert result is None

    def test_kline_refs_stored(self):
        """分型存储K线引用"""
        left = mk(100, 90)
        mid = mk(110, 100)
        right = mk(105, 95)
        result = detect_fractal(left, mid, right, 1)
        assert result.left is left
        assert result.mid is mid
        assert result.right is right


class TestCFractalDetector:
    def test_detect_all_empty(self):
        """空序列无分型"""
        det = CFractalDetector()
        result = det.detect_all([])
        assert result == []

    def test_detect_all_two_klines(self):
        """不足3根K线无分型"""
        det = CFractalDetector()
        result = det.detect_all([mk(100, 90), mk(110, 100)])
        assert result == []

    def test_detect_all_single_top(self):
        """单个顶分型"""
        klines = [mk(100, 90), mk(110, 100), mk(105, 95)]
        det = CFractalDetector()
        result = det.detect_all(klines)
        assert len(result) == 1
        assert result[0].is_top

    def test_detect_all_single_bottom(self):
        """单个底分型"""
        klines = [mk(110, 100), mk(95, 85), mk(105, 95)]
        det = CFractalDetector()
        result = det.detect_all(klines)
        assert len(result) == 1
        assert result[0].is_bottom

    def test_detect_all_alternating(self):
        """交替顶底分型"""
        # 顶 底 顶
        klines = [
            mk(100, 90),   # 0
            mk(110, 100),  # 1 顶
            mk(100, 90),   # 2
            mk(95, 85),    # 3 底
            mk(105, 95),   # 4
            mk(110, 100),  # 5 顶
            mk(100, 90),   # 6
        ]
        det = CFractalDetector()
        result = det.detect_all(klines)
        types = [f.fractal_type for f in result]
        # idx 1=TOP, idx 3=BOTTOM, idx 5=TOP
        assert len(result) == 3
        assert types == [FractalType.TOP, FractalType.BOTTOM, FractalType.TOP]

    def test_consecutive_same_type_only_first(self):
        """连续同类型: 多个相邻顶分型"""
        # 两个可能的顶分型
        klines = [
            mk(100, 90),   # 0
            mk(112, 102),  # 1 顶
            mk(110, 100),  # 2 也是顶? high < left, no
            mk(105, 95),   # 3
        ]
        det = CFractalDetector()
        result = det.detect_all(klines)
        # idx 1 vs (0,2): 112>100, 112>110, 102>90, 102>100 → TOP
        # idx 2 vs (1,3): 110<112 → not top
        assert len(result) == 1
        assert result[0].kline_idx == 1

    def test_incremental_consistency(self):
        """增量检测与全量检测结果一致"""
        klines = [
            mk(100, 90),   # 0
            mk(110, 100),  # 1
            mk(105, 95),   # 2
            mk(95, 85),    # 3
            mk(105, 95),   # 4
            mk(110, 100),  # 5
            mk(100, 90),   # 6
        ]
        # 全量
        det_full = CFractalDetector()
        full = det_full.detect_all(klines)

        # 增量
        det_inc = CFractalDetector()
        for i in range(3, len(klines) + 1):
            det_inc.detect_incremental(klines[:i])
        inc = det_inc.fractals

        assert len(full) == len(inc)
        for f, g in zip(full, inc):
            assert f.fractal_type == g.fractal_type
            assert f.kline_idx == g.kline_idx

    def test_no_fractal_flat_sequence(self):
        """平坦序列无分型"""
        klines = [mk(100, 90)] * 5
        det = CFractalDetector()
        result = det.detect_all(klines)
        assert result == []

    def test_properties(self):
        """is_top / is_bottom 属性"""
        f = CFractal(fractal_type=FractalType.TOP, kline_idx=1, price=110)
        assert f.is_top is True
        assert f.is_bottom is False
