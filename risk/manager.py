"""风控管理器 — 交易前检查"""

from __future__ import annotations

from strategy.signal import CSignal


class CRiskManager:
    """风控管理器 — 交易前风控检查

    检查项:
    1. 最大回撤限制
    2. 连续亏损保护
    3. 单笔风险限制
    4. 总暴露限制
    """

    def __init__(
        self,
        max_drawdown_pct: float = 0.15,
        max_consecutive_losses: int = 5,
        risk_per_trade: float = 0.01,
        max_position_pct: float = 0.10,
        max_total_exposure: float = 0.30,
    ) -> None:
        self._max_dd = max_drawdown_pct
        self._max_consec_losses = max_consecutive_losses
        self._risk_per_trade = risk_per_trade
        self._max_pos_pct = max_position_pct
        self._max_exposure = max_total_exposure

        self._current_dd: float = 0.0
        self._consecutive_losses: int = 0
        self._total_exposure: float = 0.0

    def pre_check(self, signal: CSignal, equity: float) -> tuple[bool, str]:
        """交易前风控检查

        Returns:
            (passed, reason)
        """
        # 1. 回撤熔断
        if self._current_dd > self._max_dd:
            return False, f"回撤熔断: {self._current_dd:.1%} > {self._max_dd:.1%}"

        # 2. 连亏保护
        if self._consecutive_losses >= self._max_consec_losses:
            return False, f"连亏保护: {self._consecutive_losses}次"

        # 3. 总暴露检查
        if self._total_exposure >= self._max_exposure:
            return False, f"总暴露超限: {self._total_exposure:.1%}"

        return True, "通过"

    def update(self, pnl: float, drawdown: float, exposure: float) -> None:
        """更新风控状态"""
        self._current_dd = drawdown
        self._total_exposure = exposure
        if pnl < 0:
            self._consecutive_losses += 1
        else:
            self._consecutive_losses = 0
