from __future__ import annotations

from fastapi import APIRouter, Query

from api.schemas.chan import ChanAnalysisResponse
from api.services.chan_service import run_chan_analysis
from api.services.simulator import generate_simulated_klines

router = APIRouter(prefix="/analysis", tags=["analysis"])


@router.get("/chan", response_model=ChanAnalysisResponse)
async def chan_analysis(
    n_bars: int = Query(default=300, ge=10, le=10000, description="Number of kline bars"),
    seed: int = Query(default=42, description="Random seed"),
    price: float = Query(default=50000.0, gt=0, description="Initial price"),
) -> ChanAnalysisResponse:
    """Run full Chan Theory analysis on simulated kline data."""
    klines = generate_simulated_klines(n=n_bars, initial_price=price, seed=seed)
    return run_chan_analysis(klines)
