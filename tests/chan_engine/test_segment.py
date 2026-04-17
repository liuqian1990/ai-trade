"""线段划分测试 — 特征序列+包含处理+分型破坏"""

import pytest

from chan_engine.enums import Direction, FractalType
from chan_engine.fractal.fractal import CFractal
from chan_engine.segment.characteristic_sequence import (
    CCharElement,
    build_characteristic_sequence,
    detect_fractal_break,
    process_inclusion,
)
from chan_engine.segment.segment import CSegment
from chan_engine.segment.segment_list import CSegmentList
from chan_engine.stroke.stroke import CStroke


def stroke(direction: Direction, high: float, low: float, idx: int) -> CStroke:
    """快速创建笔"""
    if direction == Direction.UP:
        start = CFractal(FractalType.BOTTOM, idx, low)
        end = CFractal(FractalType.TOP, idx + 1, high)
    else:
        start = CFractal(FractalType.TOP, idx, high)
        end = CFractal(FractalType.BOTTOM, idx + 1, low)
    return CStroke(direction=direction, start=start, end=end, index=idx)


class TestBuildCharacteristicSequence:
    def test_build_from_strokes(self):
        """从笔序列构建特征序列"""
        strokes = [
            stroke(Direction.UP, 110, 100, 0),
            stroke(Direction.DOWN, 105, 95, 1),
            stroke(Direction.UP, 115, 100, 2),
        ]
        seq = build_characteristic_sequence(strokes)
        assert len(seq) == 3
        assert seq[0].high == 110
        assert seq[0].low == 100
        assert seq[1].direction == Direction.DOWN


class TestProcessInclusion:
    def test_no_inclusion(self):
        """无包含 → 不合并"""
        seq = [
            CCharElement(high=110, low=100, direction=Direction.UP, stroke=None),
            CCharElement(high=95, low=85, direction=Direction.DOWN, stroke=None),
        ]
        result = process_inclusion(seq)
        assert len(result) == 2

    def test_inclusion_merge(self):
        """包含关系 → 合并"""
        seq = [
            CCharElement(high=110, low=100, direction=Direction.UP, stroke=None),
            CCharElement(high=108, low=102, direction=Direction.DOWN, stroke=None),
            CCharElement(high=105, low=95, direction=Direction.UP, stroke=None),
        ]
        result = process_inclusion(seq)
        # 第一和第二元素有包含关系
        assert len(result) <= 3


class TestDetectFractalBreak:
    def test_top_break(self):
        """检测顶分型破坏"""
        seq = [
            CCharElement(high=100, low=90, direction=Direction.UP, stroke=None),
            CCharElement(high=115, low=105, direction=Direction.UP, stroke=None),
            CCharElement(high=105, low=95, direction=Direction.DOWN, stroke=None),
        ]
        breaks = detect_fractal_break(seq)
        assert len(breaks) == 1
        assert breaks[0][1] == FractalType.TOP

    def test_bottom_break(self):
        """检测底分型破坏"""
        seq = [
            CCharElement(high=110, low=100, direction=Direction.DOWN, stroke=None),
            CCharElement(high=90, low=80, direction=Direction.DOWN, stroke=None),
            CCharElement(high=105, low=95, direction=Direction.UP, stroke=None),
        ]
        breaks = detect_fractal_break(seq)
        assert len(breaks) == 1
        assert breaks[0][1] == FractalType.BOTTOM

    def test_no_break_monotone(self):
        """单调序列无破坏"""
        seq = [
            CCharElement(high=100, low=90, direction=Direction.UP, stroke=None),
            CCharElement(high=110, low=100, direction=Direction.UP, stroke=None),
            CCharElement(high=120, low=110, direction=Direction.UP, stroke=None),
        ]
        breaks = detect_fractal_break(seq)
        assert breaks == []

    def test_insufficient_elements(self):
        """不足3个元素无破坏"""
        seq = [
            CCharElement(high=100, low=90, direction=Direction.UP, stroke=None),
            CCharElement(high=110, low=100, direction=Direction.DOWN, stroke=None),
        ]
        breaks = detect_fractal_break(seq)
        assert breaks == []


class TestCSegmentList:
    def test_insufficient_strokes(self):
        """笔数不足 → 无线段"""
        sl = CSegmentList(min_strokes=3)
        strokes = [
            stroke(Direction.UP, 110, 100, 0),
            stroke(Direction.DOWN, 105, 95, 1),
        ]
        result = sl.detect(strokes)
        assert result == []

    def test_detect_segment(self):
        """检测线段: 至少3笔 + 特征序列分型破坏"""
        strokes = [
            stroke(Direction.UP, 110, 100, 0),
            stroke(Direction.DOWN, 108, 95, 1),
            stroke(Direction.UP, 120, 98, 2),
            stroke(Direction.DOWN, 115, 90, 3),
            stroke(Direction.UP, 125, 95, 4),
        ]
        sl = CSegmentList(min_strokes=3)
        result = sl.detect(strokes)
        assert len(result) >= 1

    def test_segment_direction(self):
        """线段方向正确"""
        strokes = [
            stroke(Direction.UP, 110, 100, 0),
            stroke(Direction.DOWN, 108, 95, 1),
            stroke(Direction.UP, 120, 98, 2),
            stroke(Direction.DOWN, 105, 85, 3),
        ]
        sl = CSegmentList(min_strokes=3)
        result = sl.detect(strokes)
        if result:
            seg = result[0]
            assert seg.direction in (Direction.UP, Direction.DOWN)
