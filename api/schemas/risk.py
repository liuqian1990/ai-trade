from __future__ import annotations

from typing import List

from pydantic import BaseModel, Field


class MonteCarloRequest(BaseModel):
    trade_pnls: List[float]
    initial_capital: float = Field(default=100000.0, gt=0)
    n_simulations: int = Field(default=10000, ge=100, le=100000)


class MonteCarloResponse(BaseModel):
    ruin_prob: float
    p95_max_dd: float
    p50_final_equity: float


class RiskMetricsResponse(BaseModel):
    sharpe_ratio: float
    sortino_ratio: float
    max_drawdown: float
    win_rate: float
    profit_factor: float
    total_trades: int
    total_pnl: float
    initial_capital: float
    final_equity: float
    monte_carlo: MonteCarloResponse
