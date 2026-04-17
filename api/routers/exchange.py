from __future__ import annotations

from fastapi import APIRouter, Query

from api.schemas.chan import ChanAnalysisResponse
from api.services.chan_service import run_chan_analysis
from api.services.exchange import fetch_klines, list_exchanges

router = APIRouter(prefix="/exchange", tags=["exchange"])


@router.get("/list")
async def exchange_list() -> dict:
    """List supported exchanges, trading pairs, and intervals."""
    return list_exchanges()


@router.get("/klines", response_model=ChanAnalysisResponse)
async def exchange_klines_analysis(
    exchange: str = Query(default="binance", description="Exchange: binance or okx"),
    pair: str = Query(default="BTC/USDT", description="Trading pair"),
    interval: str = Query(default="1h", description="K-line interval"),
    limit: int = Query(default=300, ge=10, le=1000, description="Number of bars"),
) -> ChanAnalysisResponse:
    """Fetch real K-line data from exchange and run Chan Theory analysis."""
    klines = await fetch_klines(exchange=exchange, pair=pair, interval=interval, limit=limit)
    return run_chan_analysis(klines)
