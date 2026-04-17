"""止损管理 — 固定/追踪/缠论结构止损"""

from __future__ import annotations


class CStopLossManager:
    """止损管理器"""

    @staticmethod
    def fixed_stop(entry_price: float, stop_pct: float, side: str = "long") -> float:
        """固定百分比止损"""
        if side == "long":
            return entry_price * (1 - stop_pct)
        else:
            return entry_price * (1 + stop_pct)

    @staticmethod
    def trailing_stop(
        current_price: float,
        highest_price: float,
        trail_pct: float,
        side: str = "long",
    ) -> float:
        """追踪止损"""
        if side == "long":
            return highest_price * (1 - trail_pct)
        else:
            return highest_price * (1 + trail_pct)

    @staticmethod
    def atr_stop(
        entry_price: float,
        atr: float,
        multiplier: float = 1.5,
        side: str = "long",
    ) -> float:
        """ATR止损"""
        if side == "long":
            return entry_price - atr * multiplier
        else:
            return entry_price + atr * multiplier

    @staticmethod
    def chan_structure_stop(
        entry_price: float,
        pivot_low: float | None = None,
        pivot_high: float | None = None,
        side: str = "long",
    ) -> float:
        """缠论结构止损 — 放在前低/前高下方"""
        if side == "long" and pivot_low:
            return pivot_low
        elif side == "short" and pivot_high:
            return pivot_high
        return entry_price
