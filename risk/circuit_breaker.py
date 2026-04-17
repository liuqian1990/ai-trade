"""熔断器 — 回撤熔断+连亏保护"""

from __future__ import annotations

from datetime import datetime


class CCircuitBreaker:
    """熔断器 — 极端情况停止交易"""

    def __init__(
        self,
        max_drawdown_pct: float = 0.15,
        max_consecutive_losses: int = 5,
        max_daily_loss_pct: float = 0.05,
    ) -> None:
        self._max_dd = max_drawdown_pct
        self._max_consec = max_consecutive_losses
        self._max_daily_loss = max_daily_loss_pct

        self._tripped = False
        self._reason = ""
        self._consecutive_losses = 0
        self._daily_pnl = 0.0
        self._initial_equity = 0.0

    @property
    def is_tripped(self) -> bool:
        return self._tripped

    @property
    def reason(self) -> str:
        return self._reason

    def check(self, current_dd: float, daily_pnl: float, equity: float) -> bool:
        """检查是否触发熔断

        Returns:
            True 如果安全, False 如果熔断
        """
        if self._tripped:
            return False

        if self._initial_equity == 0:
            self._initial_equity = equity

        # 回撤熔断
        if current_dd > self._max_dd:
            self._tripped = True
            self._reason = f"回撤熔断: {current_dd:.1%}"
            return False

        # 连亏保护
        if self._consecutive_losses >= self._max_consec:
            self._tripped = True
            self._reason = f"连亏保护: {self._consecutive_losses}次"
            return False

        # 日损失限制
        if self._initial_equity > 0:
            daily_loss_pct = abs(min(daily_pnl, 0)) / self._initial_equity
            if daily_loss_pct > self._max_daily_loss:
                self._tripped = True
                self._reason = f"日损失超限: {daily_loss_pct:.1%}"
                return False

        return True

    def record_trade(self, pnl: float) -> None:
        self._daily_pnl += pnl
        if pnl < 0:
            self._consecutive_losses += 1
        else:
            self._consecutive_losses = 0

    def reset_day(self) -> None:
        self._daily_pnl = 0.0

    def reset_all(self) -> None:
        self._tripped = False
        self._reason = ""
        self._consecutive_losses = 0
        self._daily_pnl = 0.0
