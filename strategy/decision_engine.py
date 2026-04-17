"""综合决策引擎 — 7层管线

Market Regime → Liquidity → Cooldown → Risk Pre-check
→ AI Scorer → Frequency Control → Execute
"""

from __future__ import annotations

from chan_engine.analyzer import CChanResult
from strategy.chan_strategy import CChanStrategy
from strategy.frequency_controller import CTradeFrequencyController
from strategy.market_regime import CMarketRegimeDetector
from strategy.signal import CSignal
from strategy.signal_filter import CSignalCooldown


class CDecisionEngine:
    """综合决策引擎 — 逐层过滤信号"""

    def __init__(self) -> None:
        self._strategy = CChanStrategy()
        self._regime_detector = CMarketRegimeDetector()
        self._cooldown = CSignalCooldown(min_interval=6)
        self._frequency = CTradeFrequencyController()
        self._current_bar: int = 0

    def process(
        self,
        symbol: str,
        result: CChanResult,
        atr_pct: float = 0.0,
        current_bar: int = 0,
    ) -> list[CSignal]:
        """处理分析结果, 返回过滤后的交易信号

        7层管线:
        1. Market Regime: 判断市场状态
        2. 策略评估: 生成候选信号
        3. 冷却过滤: 去除重复信号
        4. 频率控制: 限制交易次数
        5. 返回最终信号列表
        """
        self._current_bar = current_bar

        # 1. Market Regime
        regime = self._regime_detector.detect(
            result.pivots, result.strokes, atr_pct
        )

        # 2. 策略评估
        candidates = self._strategy.evaluate(
            symbol, result,
            market_regime=regime,
        )

        # 3-4. 逐层过滤
        final: list[CSignal] = []
        for sig in candidates:
            # 冷却期
            if not self._cooldown.is_cooled(sig, current_bar):
                continue

            # 频率控制
            if not self._frequency.can_trade(sig):
                continue

            sig.market_regime = regime
            final.append(sig)

        return final

    def record_result(self, pnl: float) -> None:
        """记录交易结果"""
        self._frequency.record_trade(pnl)
