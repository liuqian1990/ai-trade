from __future__ import annotations

import math

from backtest.engine import CBacktestEngine
from backtest.stats.performance import CPerformanceCalculator
from chan_engine.kline.raw_kline import CKLineUnit

from api.schemas.backtest import BacktestResponse, TradeSchema


def _sanitize_float(v: float) -> float:
    """Convert inf/nan to 0.0 for JSON serialization."""
    if not math.isfinite(v):
        return 0.0
    return v


def run_backtest(
    klines: list[CKLineUnit],
    initial_capital: float = 100000.0,
) -> BacktestResponse:
    """Run backtest on simulated klines and return full results with performance metrics."""
    engine = CBacktestEngine(initial_capital=initial_capital)
    raw = engine.run(klines)

    trades = [
        TradeSchema(
            symbol=t.get("symbol", ""),
            side=t.get("side", ""),
            entry=t.get("entry", 0.0),
            exit=t.get("exit", 0.0),
            amount=t.get("amount", 0.0),
            pnl=t.get("pnl", 0.0),
        )
        for t in raw.get("trades", [])
    ]

    equity_curve = raw.get("equity_curve", [])
    trade_list = raw.get("trades", [])

    # Compute returns from equity curve for ratio calculations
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

    return BacktestResponse(
        initial_capital=raw.get("initial_capital", initial_capital),
        final_equity=raw.get("final_equity", 0.0),
        total_pnl=raw.get("total_pnl", 0.0),
        max_drawdown=raw.get("max_drawdown", 0.0),
        total_trades=raw.get("total_trades", 0),
        trades=trades,
        equity_curve=equity_curve,
        sharpe_ratio=sharpe,
        sortino_ratio=sortino,
        win_rate=wr,
        profit_factor=pf,
    )
