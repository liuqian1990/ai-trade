from __future__ import annotations

import math
from typing import Any, List, Optional, Union

from pydantic import BaseModel


def _safe_float(v: Any) -> Optional[float]:
    """Convert a value to float, turning NaN into None."""
    if v is None:
        return None
    f = float(v)
    if math.isnan(f) or math.isinf(f):
        return None
    return f


def _safe_float_list(data: List[float]) -> List[Optional[float]]:
    """Convert a list of floats, turning NaN/Inf into None."""
    return [_safe_float(v) for v in data]


class ErrorResponse(BaseModel):
    detail: str
