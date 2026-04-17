"""区间套 — 1H趋势 + 15m入场"""

from __future__ import annotations

from chan_engine.analyzer import CChanAnalyzer, CChanResult
from chan_engine.enums import TimeFrame
from strategy.signal import CSignal


class CIntervalNesting:
    """区间套策略: 大周期判方向, 小周期找入场

    1. 1H 判断趋势方向
    2. 15m 寻找同方向的买卖点入场
    3. 两层方向一致才交易
    """

    def __init__(self) -> None:
        self._analyzers: dict[TimeFrame, CChanAnalyzer] = {
            TimeFrame.H1: CChanAnalyzer(),
            TimeFrame.M15: CChanAnalyzer(),
        }

    def get_analyzer(self, timeframe: TimeFrame) -> CChanAnalyzer:
        return self._analyzers[timeframe]

    def evaluate(self, symbol: str) -> list[CSignal]:
        """区间套评估: 1H方向 + 15m信号"""
        h1_result = self._analyzers[TimeFrame.H1]._snapshot()
        m15_result = self._analyzers[TimeFrame.M15]._snapshot()

        signals: list[CSignal] = []

        # 1H趋势方向
        h1_direction = "NEUTRAL"
        if h1_result.trend:
            h1_direction = h1_result.trend.trend_type.value  # uptrend/downtrend

        if h1_direction == "consolidation":
            return signals  # 1H盘整 → 不交易

        # 15m买卖点与1H方向一致才放行
        for bsp in m15_result.bs_points:
            if h1_direction == "uptrend" and bsp.is_buy:
                signals.append(CSignal(
                    symbol=symbol,
                    bsp_type=bsp.bsp_type,
                    price=bsp.price,
                    direction="long",
                    confidence=0.8,
                    timeframe="15m",
                    metadata={"h1_trend": h1_direction},
                ))
            elif h1_direction == "downtrend" and bsp.is_sell:
                signals.append(CSignal(
                    symbol=symbol,
                    bsp_type=bsp.bsp_type,
                    price=bsp.price,
                    direction="short",
                    confidence=0.8,
                    timeframe="15m",
                    metadata={"h1_trend": h1_direction},
                ))

        return signals
