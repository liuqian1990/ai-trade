"""背驰检测测试 — MACD面积比较法"""

import pytest

from chan_engine.enums import Direction, DivergenceType, FractalType
from chan_engine.divergence.divergence import CDivergence
from chan_engine.divergence.divergence_detector import CDivergenceDetector
from chan_engine.divergence.macd import calc_macd, calc_macd_area
from chan_engine.fractal.fractal import CFractal
from chan_engine.stroke.stroke import CStroke


def stroke(direction: Direction, high: float, low: float, idx: int,
           start_idx: int = 0, end_idx: int = 0) -> CStroke:
    if direction == Direction.UP:
        start = CFractal(FractalType.BOTTOM, start_idx, low)
        end = CFractal(FractalType.TOP, end_idx, high)
    else:
        start = CFractal(FractalType.TOP, start_idx, high)
        end = CFractal(FractalType.BOTTOM, end_idx, low)
    return CStroke(direction=direction, start=start, end=end, index=idx)


class TestMACDArea:
    def test_calc_area(self):
        """MACD面积计算"""
        histogram = [0.0, 1.0, 2.0, 1.5, 0.5, -1.0, -2.0, -0.5]
        area = calc_macd_area(histogram, 0, 3)
        assert area == pytest.approx(4.5)

    def test_calc_area_all_nan(self):
        """全NaN区域面积为0"""
        histogram = [float("nan")] * 5
        area = calc_macd_area(histogram, 0, 4)
        assert area == 0.0


class TestCDivergence:
    def test_top_divergence(self):
        """顶背驰属性"""
        d = CDivergence(divergence_type=DivergenceType.TOP, ratio=0.6)
        assert d.is_top_divergence is True
        assert d.is_bottom_divergence is False

    def test_bottom_divergence(self):
        """底背驰属性"""
        d = CDivergence(divergence_type=DivergenceType.BOTTOM, ratio=0.5)
        assert d.is_bottom_divergence is True


class TestCDivergenceDetector:
    def test_insufficient_strokes(self):
        """笔数不足 → 无背驰"""
        det = CDivergenceDetector()
        result = det.detect([stroke(Direction.UP, 110, 100, 0)], [100, 105, 110])
        assert result == []

    def test_no_divergence_different_direction(self):
        """不同方向的笔不比较"""
        det = CDivergenceDetector()
        strokes = [
            stroke(Direction.UP, 110, 100, 0, 0, 5),
            stroke(Direction.DOWN, 105, 95, 1, 5, 10),
        ]
        prices = list(range(100, 112))
        result = det.detect(strokes, prices)
        assert result == []  # 方向不同，不比较
