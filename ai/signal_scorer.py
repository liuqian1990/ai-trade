"""AI信号评分器"""

from __future__ import annotations

from ai.client import CLLMClient
from strategy.signal import CSignal


class CSignalScorer:
    """AI信号评分器 — 对信号打分 (0-1)"""

    def __init__(self) -> None:
        self._client = CLLMClient()

    def score(self, signal: CSignal, market_context: dict | None = None) -> float:
        """对信号进行AI评分

        Returns:
            0-1 评分, 1=最强信号
        """
        prompt = self._build_prompt(signal, market_context)
        try:
            result = self._client.chat_json([
                {"role": "system", "content": "你是一个加密货币交易信号评分器。对信号进行0-1评分。返回JSON: {\"score\": 0.0-1.0, \"reason\": \"...\"}"},
                {"role": "user", "content": prompt},
            ])
            score = float(result.get("score", 0.5))
            return max(0.0, min(1.0, score))
        except Exception:
            return 0.5  # AI不可用时返回中性评分

    def _build_prompt(self, signal: CSignal, context: dict | None) -> str:
        parts = [
            f"交易对: {signal.symbol}",
            f"信号类型: {signal.bsp_type.value}",
            f"方向: {signal.direction}",
            f"价格: {signal.price}",
            f"置信度: {signal.confidence:.2f}",
            f"趋势能量: {signal.energy_score:.1f}",
            f"市场状态: {signal.market_regime}",
        ]
        if context:
            for k, v in context.items():
                parts.append(f"{k}: {v}")
        return "\n".join(parts)
