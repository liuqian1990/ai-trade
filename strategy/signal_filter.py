"""信号冷却/去重"""

from __future__ import annotations

from strategy.signal import CSignal


class CSignalCooldown:
    """信号冷却器 — 防止短时间内重复交易

    规则:
    - 同symbol+同direction的信号需间隔 min_interval_bars 根K线
    - 同symbol反方向信号立即放行
    """

    def __init__(self, min_interval: int = 6) -> None:
        self._min_interval = min_interval
        self._last_signal: dict[str, int] = {}  # key → bar_index

    def is_cooled(self, signal: CSignal, current_bar: int) -> bool:
        """检查信号是否通过冷却期"""
        key = f"{signal.symbol}_{signal.direction}"
        last = self._last_signal.get(key, -999)
        if current_bar - last >= self._min_interval:
            self._last_signal[key] = current_bar
            return True
        return False

    def reset(self) -> None:
        self._last_signal.clear()
