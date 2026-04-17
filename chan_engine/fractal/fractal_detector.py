"""分型检测器 — 从合并K线序列中识别顶底分型"""

from __future__ import annotations

from chan_engine.enums import FractalType
from chan_engine.fractal.fractal import CFractal
from chan_engine.kline.merged_kline import CMergedKLine


def detect_fractal(
    left: CMergedKLine, mid: CMergedKLine, right: CMergedKLine, mid_idx: int
) -> CFractal | None:
    """检测单组三根K线是否构成分型

    顶分型条件:
        mid.high > left.high AND mid.high > right.high
        mid.low > left.low AND mid.low > right.low

    底分型条件:
        mid.high < left.high AND mid.high < right.high
        mid.low < left.low AND mid.low < right.low

    Args:
        left: 左侧合并K线
        mid: 中间合并K线
        right: 右侧合并K线
        mid_idx: 中间K线在序列中的索引

    Returns:
        CFractal 如果检测到分型，否则 None
    """
    # 顶分型: 中间K线完全高于两侧
    if mid.high > left.high and mid.high > right.high and \
       mid.low > left.low and mid.low > right.low:
        return CFractal(
            fractal_type=FractalType.TOP,
            kline_idx=mid_idx,
            price=mid.high,
            left=left,
            mid=mid,
            right=right,
        )

    # 底分型: 中间K线完全低于两侧
    if mid.high < left.high and mid.high < right.high and \
       mid.low < left.low and mid.low < right.low:
        return CFractal(
            fractal_type=FractalType.BOTTOM,
            kline_idx=mid_idx,
            price=mid.low,
            left=left,
            mid=mid,
            right=right,
        )

    return None


class CFractalDetector:
    """分型检测器 — 支持全量和增量检测"""

    def __init__(self) -> None:
        self._fractals: list[CFractal] = []

    @property
    def fractals(self) -> list[CFractal]:
        return self._fractals

    def detect_all(self, merged_klines: list[CMergedKLine]) -> list[CFractal]:
        """全量检测: 扫描整个合并K线序列

        Returns:
            按索引排序的分型列表
        """
        self._fractals.clear()
        if len(merged_klines) < 3:
            return self._fractals

        for i in range(1, len(merged_klines) - 1):
            result = detect_fractal(
                merged_klines[i - 1],
                merged_klines[i],
                merged_klines[i + 1],
                i,
            )
            if result is not None:
                self._fractals.append(result)

        return self._fractals

    def detect_incremental(
        self, merged_klines: list[CMergedKLine]
    ) -> CFractal | None:
        """增量检测: 只检查最后一组三K线窗口

        当新K线追加后，只有倒数第2根可能成为分型中心。

        Returns:
            新检测到的分型，或 None
        """
        n = len(merged_klines)
        if n < 3:
            return None

        # 检查倒数第2根K线作为分型中心
        i = n - 2
        result = detect_fractal(
            merged_klines[i - 1],
            merged_klines[i],
            merged_klines[i + 1],
            i,
        )

        if result is not None:
            # 检查是否与最后一个已检测分型重复
            if self._fractals and self._fractals[-1].kline_idx == i:
                return None  # 已存在
            self._fractals.append(result)
            return result

        return None
