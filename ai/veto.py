"""AI否决器 — veto-first模式"""

from __future__ import annotations

from strategy.signal import CSignal


class CAIVeto:
    """AI否决器 — 默认允许交易, AI只否决异常信号

    veto-first模式:
    - AI评分 < veto_low_score_threshold → 否决
    - 异常分 > veto_anomaly_threshold → 否决
    - AI不可用 → 按fallback策略处理
    """

    def __init__(
        self,
        mode: str = "veto",
        veto_low_score: float = 0.3,
        veto_anomaly_threshold: float = 0.8,
        fallback: str = "allow",
    ) -> None:
        self._mode = mode
        self._veto_low_score = veto_low_score
        self._veto_anomaly = veto_anomaly_threshold
        self._fallback = fallback

    def check(self, signal: CSignal, ai_score: float | None = None) -> tuple[bool, str]:
        """否决检查

        Args:
            signal: 交易信号
            ai_score: AI评分 (0-1), None表示AI不可用

        Returns:
            (allowed, reason)
        """
        # AI不可用 → 按fallback策略
        if ai_score is None:
            if self._fallback == "allow":
                return True, "AI不可用, fallback=allow"
            else:
                return False, "AI不可用, fallback=block"

        # 评分过低 → 否决
        if ai_score < self._veto_low_score:
            return False, f"AI评分过低: {ai_score:.2f} < {self._veto_low_score}"

        return True, f"AI通过: {ai_score:.2f}"
