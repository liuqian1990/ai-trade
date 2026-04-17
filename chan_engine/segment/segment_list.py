"""线段列表 — 从笔序列检测线段"""

from __future__ import annotations

from chan_engine.enums import Direction
from chan_engine.segment.characteristic_sequence import (
    build_characteristic_sequence,
    detect_fractal_break,
    process_inclusion,
)
from chan_engine.segment.segment import CSegment
from chan_engine.stroke.stroke import CStroke


class CSegmentList:
    """线段列表 — 特征序列分型破坏法检测线段

    核心算法:
    1. 从笔序列构建特征序列
    2. 对特征序列做包含处理
    3. 在处理后的特征序列中检测分型破坏
    4. 分型破坏位置确定线段终点
    """

    def __init__(self, min_strokes: int = 3) -> None:
        self._min_strokes = min_strokes
        self._segments: list[CSegment] = []

    @property
    def segments(self) -> list[CSegment]:
        return self._segments

    def detect(self, strokes: list[CStroke]) -> list[CSegment]:
        """从笔序列检测所有线段

        Args:
            strokes: 按顺序排列的笔列表

        Returns:
            检测到的线段列表
        """
        self._segments.clear()

        if len(strokes) < self._min_strokes:
            return self._segments

        # 1. 构建特征序列
        char_seq = build_characteristic_sequence(strokes)

        # 2. 包含处理
        processed = process_inclusion(char_seq)

        # 3. 检测分型破坏
        breaks = detect_fractal_break(processed)

        if not breaks:
            return self._segments

        # 4. 根据破坏位置切分线段
        # 线段起点 = 第1笔, 每次破坏确定一个线段终点
        seg_start_idx = 0

        for break_idx, break_type in breaks:
            # 找到破坏位置对应的笔索引
            # processed[break_idx] 对应某个 stroke
            break_stroke_idx = processed[break_idx].stroke.index

            # 线段至少包含 min_strokes 笔
            stroke_count = break_stroke_idx - seg_start_idx + 1
            if stroke_count < self._min_strokes:
                continue

            # 确定线段方向
            if break_type.value == "top":
                direction = Direction.UP
            else:
                direction = Direction.DOWN

            segment = CSegment(
                direction=direction,
                start=strokes[seg_start_idx],
                end=strokes[break_stroke_idx],
                index=len(self._segments),
            )
            self._segments.append(segment)
            seg_start_idx = break_stroke_idx

        return self._segments
