from __future__ import annotations

import random

from chan_engine.kline.raw_kline import CKLineUnit


def generate_simulated_klines(
    n: int,
    initial_price: float = 50000.0,
    seed: int = 42,
) -> list[CKLineUnit]:
    """Generate simulated OHLCV kline data for testing and demos."""
    random.seed(seed)
    klines: list[CKLineUnit] = []
    price = initial_price
    for i in range(n):
        o = price
        h = price + random.uniform(100, 500)
        l = price - random.uniform(100, 500)
        c = price + random.uniform(-300, 300)
        klines.append(
            CKLineUnit(
                timestamp=i * 3600000,
                open=o,
                high=h,
                low=l,
                close=c,
                volume=random.uniform(10, 100),
            )
        )
        price = c
    return klines
