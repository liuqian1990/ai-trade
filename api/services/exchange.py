"""Exchange data sources — fetch real K-line data from Binance and OKX public APIs."""
from __future__ import annotations

import time
from typing import Literal

import httpx
from chan_engine.kline.raw_kline import CKLineUnit

# Map user-friendly interval to exchange-specific values
_INTERVAL_MAP: dict[str, dict[str, str]] = {
    "1m":  {"binance": "1m",  "okx": "1m"},
    "5m":  {"binance": "5m",  "okx": "5m"},
    "15m": {"binance": "15m", "okx": "15m"},
    "1h":  {"binance": "1h",  "okx": "1H"},
    "4h":  {"binance": "4h",  "okx": "4H"},
    "1d":  {"binance": "1d",  "okx": "1D"},
}

_SUPPORTED_PAIRS: dict[str, dict[str, str]] = {
    "BTC/USDT":  {"binance": "BTCUSDT",  "okx": "BTC-USDT"},
    "ETH/USDT":  {"binance": "ETHUSDT",  "okx": "ETH-USDT"},
    "SOL/USDT":  {"binance": "SOLUSDT",  "okx": "SOL-USDT"},
    "BNB/USDT":  {"binance": "BNBUSDT",  "okx": "BNB-USDT"},
    "XRP/USDT":  {"binance": "XRPUSDT",  "okx": "XRP-USDT"},
    "DOGE/USDT": {"binance": "DOGEUSDT", "okx": "DOGE-USDT"},
}


def list_exchanges() -> dict:
    """Return supported exchanges, pairs and intervals."""
    return {
        "exchanges": ["binance", "okx"],
        "pairs": list(_SUPPORTED_PAIRS.keys()),
        "intervals": list(_INTERVAL_MAP.keys()),
    }


def _pair_symbol(pair: str, exchange: str) -> str:
    """Convert universal pair to exchange-specific symbol."""
    info = _SUPPORTED_PAIRS.get(pair)
    if not info:
        raise ValueError(f"Unsupported pair: {pair}")
    return info[exchange]


def _interval_symbol(interval: str, exchange: str) -> str:
    """Convert universal interval to exchange-specific value."""
    info = _INTERVAL_MAP.get(interval)
    if not info:
        raise ValueError(f"Unsupported interval: {interval}")
    return info[exchange]


async def fetch_klines(
    exchange: Literal["binance", "okx"],
    pair: str = "BTC/USDT",
    interval: str = "1h",
    limit: int = 500,
) -> list[CKLineUnit]:
    """Fetch real K-line data from exchange public API.

    Returns list of CKLineUnit in chronological order (oldest first).
    """
    if exchange == "binance":
        return await _fetch_binance(pair, interval, limit)
    elif exchange == "okx":
        return await _fetch_okx(pair, interval, limit)
    else:
        raise ValueError(f"Unknown exchange: {exchange}")


async def _fetch_binance(
    pair: str, interval: str, limit: int
) -> list[CKLineUnit]:
    """Binance public K-line API — no auth required."""
    symbol = _pair_symbol(pair, "binance")
    bi = _interval_symbol(interval, "binance")
    url = "https://api.binance.com/api/v3/klines"
    params = {"symbol": symbol, "interval": bi, "limit": min(limit, 1000)}

    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(url, params=params)
        resp.raise_for_status()
        data = resp.json()

    klines: list[CKLineUnit] = []
    for row in data:
        klines.append(CKLineUnit(
            timestamp=int(row[0]),
            open=float(row[1]),
            high=float(row[2]),
            low=float(row[3]),
            close=float(row[4]),
            volume=float(row[5]),
        ))
    return klines


async def _fetch_okx(
    pair: str, interval: str, limit: int
) -> list[CKLineUnit]:
    """OKX public candle API — no auth required."""
    inst_id = _pair_symbol(pair, "okx")
    bar = _interval_symbol(interval, "okx")
    url = "https://www.okx.com/api/v5/market/candles"
    params = {"instId": inst_id, "bar": bar, "limit": str(min(limit, 300))}

    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(url, params=params)
        resp.raise_for_status()
        body = resp.json()

    # OKX returns newest first, reverse to chronological
    rows = list(reversed(body.get("data", [])))
    klines: list[CKLineUnit] = []
    for row in rows:
        klines.append(CKLineUnit(
            timestamp=int(row[0]),
            open=float(row[1]),
            high=float(row[2]),
            low=float(row[3]),
            close=float(row[4]),
            volume=float(row[5]),
        ))
    return klines
