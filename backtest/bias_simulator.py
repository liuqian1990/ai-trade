"""回测-实盘偏差模拟器"""

from __future__ import annotations

import random


class CBiasSimulator:
    """偏差模拟器 — 模拟回测与实盘之间的各种偏差

    偏差来源:
    1. 滑点偏差 (实际滑点可能更大)
    2. 延迟偏差 (信号到执行的延迟)
    3. 流动性偏差 (大单冲击)
    """

    def simulate(
        self,
        equity_curve: list[float],
        slippage_bias_pct: float = 0.001,
        delay_bars: int = 1,
        n_simulations: int = 1000,
    ) -> dict:
        """运行偏差模拟"""
        profitable_count = 0
        pnls: list[float] = []

        for _ in range(n_simulations):
            simulated_pnl = self._apply_biases(
                equity_curve, slippage_bias_pct, delay_bars
            )
            pnls.append(simulated_pnl)
            if simulated_pnl > 0:
                profitable_count += 1

        pnls.sort()
        p50 = pnls[len(pnls) // 2]

        return {
            "profitable_ratio": profitable_count / n_simulations,
            "p50_pnl": p50,
            "p95_pnl": pnls[int(len(pnls) * 0.95)],
            "go_no_go": p50 > 0,
        }

    def _apply_biases(
        self,
        equity_curve: list[float],
        slippage_bias: float,
        delay_bars: int,
    ) -> float:
        """应用随机偏差"""
        if len(equity_curve) < 2:
            return 0.0

        total_pnl = equity_curve[-1] - equity_curve[0]
        initial = equity_curve[0]

        # 随机滑点成本
        slippage_cost = initial * slippage_bias * random.uniform(0.5, 1.5)

        # 延迟成本 (随机)
        delay_cost = initial * 0.0005 * delay_bars * random.uniform(0.8, 1.2)

        return total_pnl - slippage_cost - delay_cost
