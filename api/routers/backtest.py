from __future__ import annotations

from fastapi import APIRouter

from api.schemas.backtest import BacktestRequest, BacktestResponse
from api.services.backtest_service import run_backtest
from api.services.exchange import fetch_klines
from api.services.simulator import generate_simulated_klines

router = APIRouter(prefix="/backtest", tags=["backtest"])


@router.post("/run", response_model=BacktestResponse)
async def run_backtest_endpoint(body: BacktestRequest) -> BacktestResponse:
    """Run a backtest on simulated or real exchange kline data with Chan Theory signals."""
    if body.exchange and body.pair and body.interval:
        klines = await fetch_klines(
            exchange=body.exchange,
            pair=body.pair,
            interval=body.interval,
            limit=body.n_bars,
        )
    else:
        klines = generate_simulated_klines(
            n=body.n_bars,
            initial_price=body.price,
            seed=body.seed,
        )
    return run_backtest(klines, initial_capital=body.initial_capital)
