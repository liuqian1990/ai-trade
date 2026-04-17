"""背驰检测器 — MACD面积比较法"""

from __future__ import annotations

from chan_engine.enums import DivergenceType
from chan_engine.divergence.divergence import CDivergence
from chan_engine.divergence.macd import calc_macd, calc_macd_area
from chan_engine.stroke.stroke import CStroke


class CDivergenceDetector:
    """背驰检测器

    算法:
    1. 计算MACD
    2. 找同方向的相邻两笔
    3. 比较两笔对应区间的MACD面积
    4. area2/area1 < threshold → 背驰
    """

    def __init__(self, threshold: float = 0.9) -> None:
        self._threshold = threshold
        self._divergences: list[CDivergence] = []

    @property
    def divergences(self) -> list[CDivergence]:
        return self._divergences

    def detect(
        self,
        strokes: list[CStroke],
        close_prices: list[float],
    ) -> list[CDivergence]:
        """从笔序列和收盘价序列检测背驰

        Args:
            strokes: 笔列表
            close_prices: 对应的收盘价序列
        """
        self._divergences.clear()
        if len(strokes) < 2 or not close_prices:
            return self._divergences

        _, _, histogram = calc_macd(close_prices)

        for i in range(1, len(strokes)):
            prev = strokes[i - 1]
            curr = strokes[i]

            # 只比较同方向的笔
            if prev.direction != curr.direction:
                continue

            # 用笔的 kline_idx 范围计算 MACD 面积
            start1 = max(0, prev.start.kline_idx if hasattr(prev.start, "kline_idx") else 0)
            end1 = max(0, prev.end.kline_idx if hasattr(prev.end, "kline_idx") else 0)
            start2 = max(0, curr.start.kline_idx if hasattr(curr.start, "kline_idx") else 0)
            end2 = max(0, curr.end.kline_idx if hasattr(curr.end, "kline_idx") else 0)

            area1 = calc_macd_area(histogram, start1, end1)
            area2 = calc_macd_area(histogram, start2, end2)

            if area1 == 0:
                continue

            ratio = area2 / area1

            if ratio < self._threshold:
                div_type = (
                    DivergenceType.TOP
                    if curr.direction.value == "up"
                    else DivergenceType.BOTTOM
                )
                self._divergences.append(CDivergence(
                    divergence_type=div_type,
                    ratio=ratio,
                    stroke1=prev,
                    stroke2=curr,
                    area1=area1,
                    area2=area2,
                ))

        return self._divergences
