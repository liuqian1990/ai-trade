from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel

from api.schemas.kline import MergedKLineSchema


class FractalSchema(BaseModel):
    fractal_type: str
    kline_idx: int
    price: float


class StrokeSchema(BaseModel):
    direction: str
    start_price: float
    end_price: float
    index: int


class SegmentSchema(BaseModel):
    direction: str
    start_price: float
    end_price: float
    index: int


class PivotSchema(BaseModel):
    zg: float
    zd: float
    gg: float
    dd: float
    is_confirmed: bool
    index: int


class BSPointSchema(BaseModel):
    bsp_type: str
    price: float
    index: int
    kline_idx: Optional[int] = None


class TrendSchema(BaseModel):
    trend_type: str
    pivot_count: int


class DivergenceSchema(BaseModel):
    divergence_type: str
    ratio: float
    area1: float
    area2: float


class ChanAnalysisResponse(BaseModel):
    merged_klines: List[MergedKLineSchema]
    fractals: List[FractalSchema]
    strokes: List[StrokeSchema]
    segments: List[SegmentSchema]
    pivots: List[PivotSchema]
    bs_points: List[BSPointSchema]
    trend: Optional[TrendSchema]
    divergences: List[DivergenceSchema]
    close_prices: List[float]
