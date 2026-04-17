from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Query

from api.schemas.risk import MonteCarloRequest, MonteCarloResponse, RiskMetricsResponse
from api.services.exchange import fetch_klines
from api.services.risk_service import compute_risk_metrics, compute_risk_metrics_from_klines, run_monte_carlo

router = APIRouter(prefix="/risk", tags=["risk"])


@router.get("/metrics", response_model=RiskMetricsResponse)
async def risk_metrics(
    n_bars: int = Query(default=500, ge=10, le=10000),
    seed: int = Query(default=42),
    capital: float = Query(default=100000.0, gt=0),
    exchange: Optional[str] = Query(default=None, description="Exchange: binance or okx"),
    pair: Optional[str] = Query(default=None, description="Trading pair, e.g. BTC/USDT"),
    interval: Optional[str] = Query(default=None, description="K-line interval, e.g. 1h"),
) -> RiskMetricsResponse:
    """Compute risk metrics from simulated or real exchange data including Monte Carlo analysis."""
    if exchange and pair and interval:
        klines = await fetch_klines(exchange=exchange, pair=pair, interval=interval, limit=n_bars)
        return compute_risk_metrics_from_klines(klines, capital=capital)
    return compute_risk_metrics(n_bars=n_bars, seed=seed, capital=capital)


@router.post("/monte-carlo", response_model=MonteCarloResponse)
async def monte_carlo_simulation(body: MonteCarloRequest) -> MonteCarloResponse:
    """Run Monte Carlo simulation on user-provided trade PnL data."""
    return run_monte_carlo(
        trade_pnls=body.trade_pnls,
        initial_capital=body.initial_capital,
        n_simulations=body.n_simulations,
    )
