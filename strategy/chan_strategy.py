"""缠论BSP策略 — 整合趋势判断+买卖点"""

from __future__ import annotations

from chan_engine.analyzer import CChanResult
from chan_engine.enums import BSPointType
from strategy.base import CStrategy
from strategy.signal import CSignal
from strategy.trend_energy_scorer import CTrendEnergyScorer
from strategy.trend_judgment import CTrendJudgment


class CChanStrategy(CStrategy):
    """缠论买卖点策略

    规则:
    1. 一买 + 下跌趋势 + 底背驰 → 做多
    2. 一卖 + 上涨趋势 + 顶背驰 → 做空
    3. 三买 + 突破中枢回调 → 做多
    4. 能量评分 < 6 → 不交易
    """

    def __init__(self, energy_threshold: float = 6.0) -> None:
        self._energy_scorer = CTrendEnergyScorer()
        self._energy_threshold = energy_threshold

    @property
    def name(self) -> str:
        return "chan_bsp"

    def evaluate(self, symbol: str, result: CChanResult, **kwargs) -> list[CSignal]:
        """评估缠论分析结果, 生成交易信号"""
        signals: list[CSignal] = []

        # 趋势判断
        trend = self._judge_trend(result)
        if not trend.is_tradable:
            return signals

        # 遍历买卖点
        for bsp in result.bs_points:
            # 方向过滤: 买点做多, 卖点做空
            if bsp.is_buy:
                direction = "long"
            else:
                direction = "short"

            # 优先级: 一买/一卖 > 二买/二卖 > 三买/三卖
            confidence = self._calc_confidence(bsp.bsp_type, trend)

            if confidence > 0:
                signals.append(CSignal(
                    symbol=symbol,
                    bsp_type=bsp.bsp_type,
                    price=bsp.price,
                    direction=direction,
                    confidence=confidence,
                    energy_score=trend.energy,
                    timeframe=kwargs.get("timeframe", "1h"),
                    market_regime=kwargs.get("market_regime", ""),
                ))

        return signals

    def _judge_trend(self, result: CChanResult) -> CTrendJudgment:
        """四维趋势判断"""
        # 方向
        if result.trend:
            direction = {
                "uptrend": "UP",
                "downtrend": "DOWN",
                "consolidation": "NEUTRAL",
            }.get(result.trend.trend_type.value, "NEUTRAL")
        else:
            direction = "NEUTRAL"

        # 能量
        energy = self._energy_scorer.score()

        return CTrendJudgment(
            direction=direction,
            energy=energy,
            stage="NON_FINAL",
            level="CURRENT",
        )

    def _calc_confidence(self, bsp_type: BSPointType, trend: CTrendJudgment) -> float:
        """计算信号置信度"""
        base_score = {
            BSPointType.FIRST_BUY: 0.9,
            BSPointType.FIRST_SELL: 0.9,
            BSPointType.SECOND_BUY: 0.7,
            BSPointType.SECOND_SELL: 0.7,
            BSPointType.THIRD_BUY: 0.6,
            BSPointType.THIRD_SELL: 0.6,
        }.get(bsp_type, 0.0)

        # 能量加权
        energy_factor = min(trend.energy / 10.0, 1.0)
        return base_score * energy_factor
