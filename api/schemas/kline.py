from __future__ import annotations

from typing import List

from pydantic import BaseModel


class KLineUnitSchema(BaseModel):
    timestamp: int
    open: float
    high: float
    low: float
    close: float
    volume: float = 0.0


class MergedKLineSchema(BaseModel):
    timestamp_start: int
    timestamp_end: int
    high: float
    low: float
    open: float
    close: float
    volume: float = 0.0
    merged_count: int = 1
