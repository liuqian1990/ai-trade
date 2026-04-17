"""特征序列 — 笔→特征序列 + 包含处理 + 分型破坏检测"""

from __future__ import annotations

from dataclasses import dataclass

from chan_engine.enums import Direction, FractalType
from chan_engine.fractal.fractal import CFractal
from chan_engine.stroke.stroke import CStroke


@dataclass
class CCharElement:
    """特征序列元素 — 每一笔对应一个特征元素"""
    high: float
    low: float
    direction: Direction
    stroke: CStroke

    @property
    def is_up(self) -> bool:
        return self.direction == Direction.UP


def build_characteristic_sequence(strokes: list[CStroke]) -> list[CCharElement]:
    """从笔序列构建特征序列

    特征序列: 将笔的高低点作为元素, 忽略笔的内部波动。
    奇数笔和偶数笔的方向交替出现。
    """
    return [
        CCharElement(
            high=s.high,
            low=s.low,
            direction=s.direction,
            stroke=s,
        )
        for s in strokes
    ]


def process_inclusion(seq: list[CCharElement]) -> list[CCharElement]:
    """特征序列包含处理

    与K线包含处理类似, 但判断方向依据:
    - 前两个元素的关系确定方向
    - 向上: 取高高 + 高低
    - 向下: 取低高 + 低低
    """
    if len(seq) <= 1:
        return list(seq)

    result: list[CCharElement] = [seq[0]]

    for i in range(1, len(seq)):
        prev = result[-1]
        curr = seq[i]

        # 判断包含关系
        if _has_inclusion(prev, curr):
            # 确定合并方向: 看前两个元素
            direction = _determine_direction(result, curr)
            if direction == Direction.UP:
                merged = CCharElement(
                    high=max(prev.high, curr.high),
                    low=max(prev.low, curr.low),
                    direction=direction,
                    stroke=curr.stroke,
                )
            else:
                merged = CCharElement(
                    high=min(prev.high, curr.high),
                    low=min(prev.low, curr.low),
                    direction=direction,
                    stroke=curr.stroke,
                )
            result[-1] = merged
        else:
            result.append(curr)

    return result


def _has_inclusion(a: CCharElement, b: CCharElement) -> bool:
    """判断两个特征元素是否存在包含关系"""
    return (a.high >= b.high and a.low <= b.low) or \
           (b.high >= a.high and b.low <= a.low)


def _determine_direction(processed: list[CCharElement], curr: CCharElement) -> Direction:
    """根据已处理序列确定当前方向"""
    if len(processed) >= 2:
        prev2 = processed[-2]
        prev1 = processed[-1]
        if prev1.high > prev2.high and prev1.low > prev2.low:
            return Direction.UP
        elif prev1.high < prev2.high and prev1.low < prev2.low:
            return Direction.DOWN
    return curr.direction


def detect_fractal_break(seq: list[CCharElement]) -> list[tuple[int, FractalType]]:
    """在特征序列中检测分型破坏

    顶分型破坏: 特征序列中 mid.high > left.high AND mid.high > right.high
    底分型破坏: 特征序列中 mid.low < left.low AND mid.low < right.low

    Returns:
        [(破坏位置, 分型类型), ...]
    """
    breaks: list[tuple[int, FractalType]] = []
    if len(seq) < 3:
        return breaks

    for i in range(1, len(seq) - 1):
        left = seq[i - 1]
        mid = seq[i]
        right = seq[i + 1]

        if mid.high > left.high and mid.high > right.high:
            breaks.append((i, FractalType.TOP))
        elif mid.low < left.low and mid.low < right.low:
            breaks.append((i, FractalType.BOTTOM))

    return breaks
