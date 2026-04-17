"""滚动窗口验证 — Walk-Forward"""

from __future__ import annotations

from chan_engine.kline.raw_kline import CKLineUnit
from backtest.engine import CBacktestEngine


class CWalkForward:
    """滚动窗口验证

    将数据分为多个窗口, 每个窗口独立回测。
    所有窗口都盈利 → 策略有效。
    """

    def __init__(self, window_size: int = 500, step: int = 250) -> None:
        self._window_size = window_size
        self._step = step

    def run(self, klines: list[CKLineUnit]) -> list[dict]:
        """运行滚动窗口验证"""
        results: list[dict] = []
        start = 0

        while start + self._window_size <= len(klines):
            window = klines[start : start + self._window_size]
            engine = CBacktestEngine()
            result = engine.run(window)
            result["window_start"] = start
            result["window_end"] = start + self._window_size
            results.append(result)
            start += self._step

        return results

    def is_all_profitable(self, results: list[dict]) -> bool:
        """所有窗口是否都盈利"""
        return all(r["total_pnl"] > 0 for r in results)
