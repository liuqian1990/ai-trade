"""绩效统计 — Sharpe/Sortino/Calmar/VaR/CVaR"""

from __future__ import annotations

import math


class CPerformanceCalculator:
    """绩效计算器"""

    @staticmethod
    def sharpe_ratio(returns: list[float], risk_free: float = 0.0) -> float:
        """Sharpe Ratio"""
        if not returns or len(returns) < 2:
            return 0.0
        avg = sum(returns) / len(returns) - risk_free
        std = math.sqrt(sum((r - sum(returns)/len(returns))**2 for r in returns) / (len(returns) - 1))
        return avg / std if std > 0 else 0.0

    @staticmethod
    def sortino_ratio(returns: list[float], risk_free: float = 0.0) -> float:
        """Sortino Ratio (只惩罚下行波动)"""
        if not returns or len(returns) < 2:
            return 0.0
        avg = sum(returns) / len(returns) - risk_free
        downside = [r for r in returns if r < 0]
        if not downside:
            return float("inf") if avg > 0 else 0.0
        down_std = math.sqrt(sum(r**2 for r in downside) / len(downside))
        return avg / down_std if down_std > 0 else 0.0

    @staticmethod
    def max_drawdown(equity_curve: list[float]) -> float:
        """最大回撤 (百分比)"""
        peak = equity_curve[0] if equity_curve else 0
        max_dd = 0.0
        for eq in equity_curve:
            if eq > peak:
                peak = eq
            dd = (peak - eq) / peak if peak > 0 else 0
            max_dd = max(max_dd, dd)
        return max_dd

    @staticmethod
    def win_rate(trades: list[dict]) -> float:
        """胜率"""
        if not trades:
            return 0.0
        wins = sum(1 for t in trades if t.get("pnl", 0) > 0)
        return wins / len(trades)

    @staticmethod
    def profit_factor(trades: list[dict]) -> float:
        """盈亏比"""
        gross_profit = sum(t.get("pnl", 0) for t in trades if t.get("pnl", 0) > 0)
        gross_loss = abs(sum(t.get("pnl", 0) for t in trades if t.get("pnl", 0) < 0))
        return gross_profit / gross_loss if gross_loss > 0 else float("inf")
