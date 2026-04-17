"""Monte Carlo 风险模拟"""

from __future__ import annotations

import random


class CMonteCarloSimulator:
    """Monte Carlo 破产概率模拟

    随机打乱交易顺序, 模拟10000次,
    统计最大回撤和破产概率。
    """

    def __init__(self, n_simulations: int = 10000) -> None:
        self._n_sims = n_simulations

    def simulate(
        self,
        trade_pnls: list[float],
        initial_capital: float = 100000.0,
        ruin_threshold: float = 0.75,
    ) -> dict:
        """运行 Monte Carlo 模拟

        Args:
            trade_pnls: 每笔交易的盈亏列表
            initial_capital: 初始资金
            ruin_threshold: 破产阈值 (净值低于初始的此比例)

        Returns:
            {"ruin_prob", "p95_max_dd", "p50_final_equity"}
        """
        if not trade_pnls:
            return {"ruin_prob": 0.0, "p95_max_dd": 0.0, "p50_final_equity": initial_capital}

        ruin_count = 0
        max_dds: list[float] = []
        final_equities: list[float] = []

        for _ in range(self._n_sims):
            shuffled = random.sample(trade_pnls, len(trade_pnls))
            capital = initial_capital
            peak = capital
            max_dd = 0.0

            for pnl in shuffled:
                capital += pnl
                peak = max(peak, capital)
                dd = (peak - capital) / peak if peak > 0 else 0
                max_dd = max(max_dd, dd)

                if capital < initial_capital * (1 - ruin_threshold):
                    ruin_count += 1
                    break

            max_dds.append(max_dd)
            final_equities.append(capital)

        max_dds.sort()
        final_equities.sort()

        p95_idx = int(len(max_dds) * 0.95)

        return {
            "ruin_prob": ruin_count / self._n_sims,
            "p95_max_dd": max_dds[min(p95_idx, len(max_dds) - 1)],
            "p50_final_equity": final_equities[len(final_equities) // 2],
        }
