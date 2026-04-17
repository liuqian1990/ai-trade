"""回测报告生成"""

from __future__ import annotations

from backtest.stats.performance import CPerformanceCalculator


class CBacktestReport:
    """回测报告生成器"""

    @staticmethod
    def generate(result: dict) -> str:
        """生成文本报告"""
        perf = CPerformanceCalculator()
        trades = result.get("trades", [])
        equity = result.get("equity_curve", [])

        lines = [
            "=" * 50,
            "           回测报告",
            "=" * 50,
            f"初始资金:   {result.get('initial_capital', 0):,.2f}",
            f"最终净值:   {result.get('final_equity', 0):,.2f}",
            f"总盈亏:     {result.get('total_pnl', 0):,.2f}",
            f"总交易次数: {result.get('total_trades', 0)}",
            f"最大回撤:   {result.get('max_drawdown', 0)*100:.2f}%",
        ]

        if trades:
            lines.append(f"胜率:       {perf.win_rate(trades)*100:.1f}%")
            lines.append(f"盈亏比:     {perf.profit_factor(trades):.2f}")

        if equity:
            returns = []
            for i in range(1, len(equity)):
                if equity[i-1] > 0:
                    returns.append((equity[i] - equity[i-1]) / equity[i-1])
            if returns:
                lines.append(f"Sharpe:     {perf.sharpe_ratio(returns):.2f}")
                lines.append(f"Sortino:    {perf.sortino_ratio(returns):.2f}")

        lines.append("=" * 50)
        return "\n".join(lines)
