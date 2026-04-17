"""中枢构建测试 — 3笔重叠+延伸+脱离"""

import pytest

from chan_engine.enums import Direction, FractalType
from chan_engine.fractal.fractal import CFractal
from chan_engine.pivot.pivot import CPivot
from chan_engine.pivot.pivot_config import CPivotConfig
from chan_engine.pivot.pivot_list import CPivotList
from chan_engine.stroke.stroke import CStroke


def stroke(direction: Direction, high: float, low: float, idx: int) -> CStroke:
    if direction == Direction.UP:
        start = CFractal(FractalType.BOTTOM, idx * 2, low)
        end = CFractal(FractalType.TOP, idx * 2 + 1, high)
    else:
        start = CFractal(FractalType.TOP, idx * 2, high)
        end = CFractal(FractalType.BOTTOM, idx * 2 + 1, low)
    return CStroke(direction=direction, start=start, end=end, index=idx)


class TestCPivot:
    def test_from_3_strokes(self):
        """3笔重叠构建中枢"""
        strokes = [
            stroke(Direction.UP, 110, 100, 0),
            stroke(Direction.DOWN, 108, 98, 1),
            stroke(Direction.UP, 112, 102, 2),
        ]
        pivot = CPivot.from_strokes(strokes)
        assert pivot.zg == min(110, 108, 112)  # 108
        assert pivot.zd == max(100, 98, 102)  # 102
        assert pivot.is_valid is True  # ZD < ZG: 102 < 108
        assert pivot.is_confirmed is True

    def test_no_overlap_invalid(self):
        """无重叠 → 无效中枢 (ZD >= ZG)"""
        strokes = [
            stroke(Direction.UP, 120, 110, 0),
            stroke(Direction.DOWN, 100, 90, 1),
            stroke(Direction.UP, 80, 70, 2),
        ]
        pivot = CPivot.from_strokes(strokes)
        assert pivot.is_valid is False  # ZD >= ZG

    def test_extend(self):
        """延伸中枢"""
        strokes = [
            stroke(Direction.UP, 110, 100, 0),
            stroke(Direction.DOWN, 108, 98, 1),
            stroke(Direction.UP, 112, 102, 2),
        ]
        pivot = CPivot.from_strokes(strokes)
        # 第4笔与中枢有重叠 → 延伸
        s4 = stroke(Direction.DOWN, 107, 101, 3)
        assert pivot.try_extend(s4) is True
        assert len(pivot.strokes) == 4

    def test_exit_up(self):
        """向上脱离中枢"""
        strokes = [
            stroke(Direction.UP, 110, 100, 0),
            stroke(Direction.DOWN, 108, 98, 1),
            stroke(Direction.UP, 112, 102, 2),
        ]
        pivot = CPivot.from_strokes(strokes)
        exit_stroke = stroke(Direction.UP, 120, 110, 3)
        assert pivot.is_exited_up(exit_stroke) is True
        assert pivot.is_exited_down(exit_stroke) is False

    def test_exit_down(self):
        """向下脱离中枢"""
        strokes = [
            stroke(Direction.UP, 110, 100, 0),
            stroke(Direction.DOWN, 108, 98, 1),
            stroke(Direction.UP, 112, 102, 2),
        ]
        pivot = CPivot.from_strokes(strokes)
        exit_stroke = stroke(Direction.DOWN, 95, 85, 3)
        assert pivot.is_exited_down(exit_stroke) is True

    def test_contains_price(self):
        """价格在中枢内"""
        strokes = [
            stroke(Direction.UP, 110, 100, 0),
            stroke(Direction.DOWN, 108, 98, 1),
            stroke(Direction.UP, 112, 102, 2),
        ]
        pivot = CPivot.from_strokes(strokes)
        assert pivot.contains_price(105) is True  # 在 [102, 108] 内
        assert pivot.contains_price(100) is False  # 在 [102, 108] 外


class TestCPivotList:
    def test_insufficient_strokes(self):
        """笔数不足 → 无中枢"""
        pl = CPivotList()
        strokes = [stroke(Direction.UP, 110, 100, 0)]
        result = pl.detect(strokes)
        assert result == []

    def test_detect_one_pivot(self):
        """检测一个中枢"""
        strokes = [
            stroke(Direction.UP, 110, 100, 0),
            stroke(Direction.DOWN, 108, 98, 1),
            stroke(Direction.UP, 112, 102, 2),  # 重叠
            stroke(Direction.DOWN, 106, 96, 3),  # 延伸
            stroke(Direction.UP, 120, 110, 4),   # 脱离
        ]
        pl = CPivotList()
        result = pl.detect(strokes)
        assert len(result) >= 1
        if result:
            assert result[0].is_valid is True

    def test_no_pivot_no_overlap(self):
        """无重叠 → 无中枢"""
        strokes = [
            stroke(Direction.UP, 110, 100, 0),
            stroke(Direction.DOWN, 95, 85, 1),
            stroke(Direction.UP, 80, 70, 2),
        ]
        pl = CPivotList()
        result = pl.detect(strokes)
        assert result == []
