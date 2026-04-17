from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field

from api.schemas.common import _safe_float_list


class EMARequest(BaseModel):
    data: List[float]
    period: int = Field(default=20, ge=1)


class SMARequest(BaseModel):
    data: List[float]
    period: int = Field(default=20, ge=1)


class RSIRequest(BaseModel):
    data: List[float]
    period: int = Field(default=14, ge=2)


class MACDRequest(BaseModel):
    data: List[float]
    fast: int = Field(default=12, ge=1)
    slow: int = Field(default=26, ge=1)
    signal: int = Field(default=9, ge=1)


class ATRRequest(BaseModel):
    high: List[float]
    low: List[float]
    close: List[float]
    period: int = Field(default=14, ge=1)


class BollingerRequest(BaseModel):
    data: List[float]
    period: int = Field(default=20, ge=1)
    std_dev: float = Field(default=2.0, gt=0)


class IndicatorResponse(BaseModel):
    values: List[Optional[float]]


class MACDResponse(BaseModel):
    dif: List[Optional[float]]
    dea: List[Optional[float]]
    histogram: List[Optional[float]]


class BollingerResponse(BaseModel):
    upper: List[Optional[float]]
    middle: List[Optional[float]]
    lower: List[Optional[float]]
