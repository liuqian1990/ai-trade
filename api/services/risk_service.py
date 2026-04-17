from __future__ import annotations

import math

from backtest.engine import CBacktestEngine
from backtest.stats.performance import CPerformanceCalculator
from risk.monte_carlo import CMonteCarloSimulator

from api.schemas.risk import MonteCarloResponse, RiskMetricsResponse
from api.services.simulator import generate_simulated_klines


def _sanitize_float(v: float) -> float:
    """Convert inf/nan to 0.0 for JSON serialization."""
    if not math.isfinite(v):
        return 0.0
    return v


def compute_risk_metrics(
    n_bars: int = 500,
    seed: int = 42,
    capital: float = 100000.0,
) -> RiskMetricsResponse:
    """Run a backtest and compute risk metrics including Monte Carlo simulation."""
    klines = generate_simulated_klines(n=n_bars, initial_price=50000.0, seed=seed)
    return compute_risk_metrics_from_klines(klines, capital=capital)


def compute_risk_metrics_from_klines(
    klines: list,
    capital: float = 100000.0,
) -> RiskMetricsResponse:
    """Compute risk metrics from pre-fetched klines (simulated or real)."""
    engine = CBacktestEngine(initial_capital=capital)
    raw = engine.run(klines)

    equity_curve = raw.get("equity_curve", [])
    trade_list = raw.get("trades", [])

    returns: list[float] = []
    for i in range(1, len(equity_curve)):
        prev = equity_curve[i - 1]
        if prev > 0:
            returns.append((equity_curve[i] - prev) / prev)
        else:
            returns.append(0.0)

    perf = CPerformanceCalculator

    sharpe = _sanitize_float(perf.sharpe_ratio(returns))
    sortino = _sanitize_float(perf.sortino_ratio(returns))
    mdd = _sanitize_float(perf.max_drawdown(equity_curve))
    wr = _sanitize_float(perf.win_rate(trade_list))
    pf = _sanitize_float(perf.profit_factor(trade_list))

    trade_pnls = [t.get("pnl", 0.0) for t in trade_list]
    mc = CMonteCarloSimulator(n_simulations=10000)
    mc_result = mc.simulate(trade_pnls, initial_capital=capital)

    mc_response = MonteCarloResponse(
        ruin_prob=mc_result["ruin_prob"],
        p95_max_dd=mc_result["p95_max_dd"],
        p50_final_equity=mc_result["p50_final_equity"],
    )

    return RiskMetricsResponse(
        sharpe_ratio=sharpe,
        sortino_ratio=sortino,
        max_drawdown=mdd,
        win_rate=wr,
        profit_factor=pf,
        total_trades=len(trade_list),
        total_pnl=raw.get("total_pnl", 0.0),
        initial_capital=raw.get("initial_capital", capital),
        final_equity=raw.get("final_equity", capital),
        monte_carlo=mc_response,
    )


def run_monte_carlo(
    trade_pnls: list[float],
    initial_capital: float = 100000.0,
    n_simulations: int = 10000,
) -> MonteCarloResponse:
    """Run Monte Carlo simulation on user-provided trade PnLs."""
    mc = CMonteCarloSimulator(n_simulations=n_simulations)
    result = mc.simulate(trade_pnls, initial_capital=initial_capital)
    return MonteCarloResponse(
        ruin_prob=result["ruin_prob"],
        p95_max_dd=result["p95_max_dd"],
        p50_final_equity=result["p50_final_equity"],
    )
