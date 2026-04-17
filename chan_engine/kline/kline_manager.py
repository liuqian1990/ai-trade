"""K线管理器 — 管理增量K线处理和包含合并"""

from __future__ import annotations

from chan_engine.enums import Direction
from chan_engine.kline.inclusion import check_inclusion, merge_up, merge_down
from chan_engine.kline.merged_kline import CMergedKLine
from chan_engine.kline.raw_kline import CKLineUnit


class CKLineManager:
    """管理K线的包含处理流水线

    维护一个合并后的K线序列。每收到一根新的原始K线:
    1. 与最后一根合并K线检查包含关系
    2. 如果包含: 按当前方向合并
    3. 如果不包含: 追加为新的合并K线，更新趋势方向
    """

    def __init__(self) -> None:
        self._merged_klines: list[CMergedKLine] = []
        self._raw_count: int = 0
        self._direction: Direction | None = None  # 当前趋势方向

    @property
    def merged_klines(self) -> list[CMergedKLine]:
        return self._merged_klines

    @property
    def direction(self) -> Direction | None:
        return self._direction

    @property
    def raw_count(self) -> int:
        return self._raw_count

    def _determine_direction(self, prev: CMergedKLine, curr: CMergedKLine) -> Direction:
        """根据相邻两根K线的位置关系确定趋势方向"""
        if curr.high > prev.high and curr.low > prev.low:
            return Direction.UP
        elif curr.high < prev.high and curr.low < prev.low:
            return Direction.DOWN
        else:
            # 包含关系 — 保持原方向
            return self._direction if self._direction else Direction.UP

    def process_new_kline(self, kline: CKLineUnit) -> bool:
        """处理一根新的原始K线

        Returns:
            True 如果合并K线列表发生了变化(追加或修改)
        """
        self._raw_count += 1
        new_merged = CMergedKLine.from_raw(kline, self._raw_count - 1)

        if not self._merged_klines:
            self._merged_klines.append(new_merged)
            return True

        last = self._merged_klines[-1]

        if check_inclusion(last, new_merged):
            # 包含关系 — 按当前方向合并
            if self._direction == Direction.UP or self._direction is None:
                self._merged_klines[-1] = merge_up(last, new_merged)
            else:
                self._merged_klines[-1] = merge_down(last, new_merged)
            return True
        else:
            # 非包含 — 追加新K线，更新方向
            self._direction = self._determine_direction(last, new_merged)
            self._merged_klines.append(new_merged)
            return True

    def process_batch(self, klines: list[CKLineUnit]) -> None:
        """批量处理多根原始K线"""
        for kline in klines:
            self.process_new_kline(kline)

    def reset(self) -> None:
        """重置状态"""
        self._merged_klines.clear()
        self._raw_count = 0
        self._direction = None
