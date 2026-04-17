"""笔检测测试 — 交替验证+同类型替换+约束"""

import pytest

from chan_engine.enums import Direction, FractalType
from chan_engine.fractal.fractal import CFractal
from chan_engine.kline.merged_kline import CMergedKLine
from chan_engine.stroke.stroke import CStroke
from chan_engine.stroke.stroke_config import CStrokeConfig
from chan_engine.stroke.stroke_list import CStrokeList


def frac(ftype: FractalType, idx: int, price: float) -> CFractal:
    """快速创建分型"""
    return CFractal(fractal_type=ftype, kline_idx=idx, price=price)


class TestCStroke:
    def test_up_stroke(self):
        """向上笔属性"""
        s = CStroke(
            direction=Direction.UP,
            start=frac(FractalType.BOTTOM, 0, 90),
            end=frac(FractalType.TOP, 3, 110),
            index=0,
        )
        assert s.is_up is True
        assert s.start_price == 90
        assert s.end_price == 110
        assert s.high == 110
        assert s.low == 90
        assert s.amplitude == 20

    def test_down_stroke(self):
        """向下笔属性"""
        s = CStroke(
            direction=Direction.DOWN,
            start=frac(FractalType.TOP, 0, 110),
            end=frac(FractalType.BOTTOM, 3, 90),
            index=0,
        )
        assert s.is_up is False
        assert s.amplitude == 20


class TestCStrokeList:
    def test_empty(self):
        """空列表"""
        sl = CStrokeList()
        assert sl.strokes == []
        assert sl.fractals == []

    def test_single_fractal_no_stroke(self):
        """单个分型不产生笔"""
        sl = CStrokeList()
        sl.add_fractal(frac(FractalType.TOP, 1, 110))
        assert len(sl.strokes) == 0
        assert len(sl.fractals) == 1

    def test_alternating_produces_stroke(self):
        """交替顶底产生笔"""
        sl = CStrokeList(CStrokeConfig(strict=False, min_klines=0))
        sl.add_fractal(frac(FractalType.TOP, 1, 110))
        sl.add_fractal(frac(FractalType.BOTTOM, 4, 90), raw_distance=6)
        assert len(sl.strokes) == 1
        assert sl.strokes[0].direction == Direction.DOWN

    def test_up_stroke_price_constraint(self):
        """向上笔: 顶价格 > 底价格"""
        sl = CStrokeList(CStrokeConfig(strict=False, min_klines=0))
        sl.add_fractal(frac(FractalType.BOTTOM, 1, 90))
        # 顶价格 <= 底价格 → 不应产生笔
        result = sl.add_fractal(frac(FractalType.TOP, 4, 85), raw_distance=6)
        assert result is False
        assert len(sl.strokes) == 0

    def test_down_stroke_price_constraint(self):
        """向下笔: 底价格 < 顶价格"""
        sl = CStrokeList(CStrokeConfig(strict=False, min_klines=0))
        sl.add_fractal(frac(FractalType.TOP, 1, 110))
        # 底价格 >= 顶价格 → 不应产生笔
        result = sl.add_fractal(frac(FractalType.BOTTOM, 4, 115), raw_distance=6)
        assert result is False
        assert len(sl.strokes) == 0

    def test_same_type_top_keep_higher(self):
        """同类型顶分型: 保留更高的"""
        sl = CStrokeList(CStrokeConfig(strict=False, min_klines=0))
        sl.add_fractal(frac(FractalType.TOP, 1, 110))
        sl.add_fractal(frac(FractalType.TOP, 2, 115))  # 更高 → 替换
        assert len(sl.fractals) == 1
        assert sl.fractals[0].price == 115

    def test_same_type_top_keep_original(self):
        """同类型顶分型: 原来更高则保留"""
        sl = CStrokeList()
        sl.add_fractal(frac(FractalType.TOP, 1, 115))
        sl.add_fractal(frac(FractalType.TOP, 2, 110))  # 更低 → 不替换
        assert sl.fractals[0].price == 115

    def test_same_type_bottom_keep_lower(self):
        """同类型底分型: 保留更低的"""
        sl = CStrokeList()
        sl.add_fractal(frac(FractalType.BOTTOM, 1, 90))
        sl.add_fractal(frac(FractalType.BOTTOM, 2, 85))  # 更低 → 替换
        assert sl.fractals[0].price == 85

    def test_strict_mode_requires_gap(self):
        """严格笔: 顶底间隔至少2根合并K线"""
        sl = CStrokeList(CStrokeConfig(strict=True, min_klines=0))
        sl.add_fractal(frac(FractalType.TOP, 1, 110))
        # 间隔不足 (idx 2-1=1 < 2)
        result = sl.add_fractal(frac(FractalType.BOTTOM, 2, 90), raw_distance=6)
        assert result is False
        # 间隔足够 (idx 4-1=3 >= 2)
        result = sl.add_fractal(frac(FractalType.BOTTOM, 4, 90), raw_distance=6)
        assert result is True

    def test_min_klines_filter(self):
        """新笔模式: 顶底间隔原始K线数"""
        sl = CStrokeList(CStrokeConfig(strict=False, min_klines=5))
        sl.add_fractal(frac(FractalType.TOP, 1, 110))
        # raw_distance=3 < 5 → 不产生笔
        result = sl.add_fractal(frac(FractalType.BOTTOM, 4, 90), raw_distance=3)
        assert result is False
        # raw_distance=6 >= 5 → 产生笔
        result = sl.add_fractal(frac(FractalType.BOTTOM, 4, 90), raw_distance=6)
        assert result is True

    def test_multiple_strokes(self):
        """多笔序列"""
        sl = CStrokeList(CStrokeConfig(strict=False, min_klines=0))
        sl.add_fractal(frac(FractalType.BOTTOM, 1, 90))
        sl.add_fractal(frac(FractalType.TOP, 4, 110), raw_distance=6)
        sl.add_fractal(frac(FractalType.BOTTOM, 7, 95), raw_distance=6)
        sl.add_fractal(frac(FractalType.TOP, 10, 120), raw_distance=6)
        assert len(sl.strokes) == 3
        assert sl.strokes[0].direction == Direction.UP
        assert sl.strokes[1].direction == Direction.DOWN
        assert sl.strokes[2].direction == Direction.UP
