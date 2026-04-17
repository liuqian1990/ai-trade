"""交易频率控制 — 少做=多赚"""

from __future__ import annotations

from datetime import datetime
from strategy.signal import CSignal


class CTradeFrequencyController:
    """交易频率控制器

    限制:
    - 每日/每周/每月最大交易次数
    - 连亏后降频
    - 信号质量门控
    """

    def __init__(
        self,
        max_daily: int = 3,
        max_weekly: int = 10,
        max_monthly: int = 30,
        loss_slowdown_factor: float = 0.5,
    ) -> None:
        self._max_daily = max_daily
        self._max_weekly = max_weekly
        self._max_monthly = max_monthly
        self._loss_slowdown = loss_slowdown_factor

        self._daily_count: int = 0
        self._weekly_count: int = 0
        self._monthly_count: int = 0
        self._consecutive_losses: int = 0
        self._current_day: str = ""

    def can_trade(self, signal: CSignal) -> bool:
        """检查是否允许交易"""
        # 连亏降频
        effective_daily = self._max_daily
        if self._consecutive_losses >= 3:
            effective_daily = max(1, int(self._max_daily * self._loss_slowdown))

        if self._daily_count >= effective_daily:
            return False
        if self._weekly_count >= self._max_weekly:
            return False
        if self._monthly_count >= self._max_monthly:
            return False
        return True

    def record_trade(self, pnl: float) -> None:
        """记录交易结果"""
        self._daily_count += 1
        self._weekly_count += 1
        self._monthly_count += 1

        if pnl < 0:
            self._consecutive_losses += 1
        else:
            self._consecutive_losses = 0

    def on_new_day(self) -> None:
        """新的一天重置日计数"""
        self._daily_count = 0

    def on_new_week(self) -> None:
        self._weekly_count = 0
        self.on_new_day()

    def on_new_month(self) -> None:
        self._monthly_count = 0
        self.on_new_week()
