from __future__ import annotations

from fastapi import APIRouter

from api.schemas.common import _safe_float_list
from api.schemas.indicators import (
    ATRRequest,
    BollingerRequest,
    BollingerResponse,
    EMARequest,
    IndicatorResponse,
    MACDRequest,
    MACDResponse,
    RSIRequest,
    SMARequest,
)
from indicators.atr import atr
from indicators.bollinger import bollinger
from indicators.ma import ema, sma
from indicators.macd import macd as calc_macd
from indicators.rsi import rsi

router = APIRouter(prefix="/indicators", tags=["indicators"])


@router.post("/ema", response_model=IndicatorResponse)
async def compute_ema(body: EMARequest) -> IndicatorResponse:
    result = ema(body.data, body.period)
    return IndicatorResponse(values=_safe_float_list(result))


@router.post("/sma", response_model=IndicatorResponse)
async def compute_sma(body: SMARequest) -> IndicatorResponse:
    result = sma(body.data, body.period)
    return IndicatorResponse(values=_safe_float_list(result))


@router.post("/rsi", response_model=IndicatorResponse)
async def compute_rsi(body: RSIRequest) -> IndicatorResponse:
    result = rsi(body.data, body.period)
    return IndicatorResponse(values=_safe_float_list(result))


@router.post("/macd", response_model=MACDResponse)
async def compute_macd(body: MACDRequest) -> MACDResponse:
    dif, dea, histogram = calc_macd(body.data, body.fast, body.slow, body.signal)
    return MACDResponse(
        dif=_safe_float_list(dif),
        dea=_safe_float_list(dea),
        histogram=_safe_float_list(histogram),
    )


@router.post("/atr", response_model=IndicatorResponse)
async def compute_atr(body: ATRRequest) -> IndicatorResponse:
    result = atr(body.high, body.low, body.close, body.period)
    return IndicatorResponse(values=_safe_float_list(result))


@router.post("/bollinger", response_model=BollingerResponse)
async def compute_bollinger(body: BollingerRequest) -> BollingerResponse:
    upper, middle, lower = bollinger(body.data, body.period, body.std_dev)
    return BollingerResponse(
        upper=_safe_float_list(upper),
        middle=_safe_float_list(middle),
        lower=_safe_float_list(lower),
    )
