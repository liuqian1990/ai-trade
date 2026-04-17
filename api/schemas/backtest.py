from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class BacktestRequest(BaseModel):
    n_bars: int = Field(default=300, ge=10, le=10000)
    initial_capital: float = Field(default=100000.0, gt=0)
    seed: int = Field(default=42)
    price: float = Field(default=50000.0, gt=0)
    # Real exchange data params
    exchange: Optional[str] = Field(default=None, description="Exchange: binance or okx")
    pair: Optional[str] = Field(default=None, description="Trading pair, e.g. BTC/USDT")
    interval: Optional[str] = Field(default=None, description="K-line interval, e.g. 1h")


class TradeSchema(BaseModel):
    symbol: str
    side: str
    entry: float
    exit: float
    amount: float
    pnl: float


class BacktestResponse(BaseModel):
    initial_capital: float
    final_equity: float
    total_pnl: float
    max_drawdown: float
    total_trades: int
    trades: List[TradeSchema]
    equity_curve: List[float]
    sharpe_ratio: float
    sortino_ratio: float
    win_rate: float
    profit_factor: float
