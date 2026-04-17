"""订单数据模型"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass
class COrder:
    """订单"""
    id: str = ""
    symbol: str = ""
    side: str = ""          # buy/sell
    type: str = "market"    # market/limit
    price: float = 0.0
    amount: float = 0.0
    filled: float = 0.0
    cost: float = 0.0
    fee: float = 0.0
    status: str = "pending" # pending/filled/canceled
    client_order_id: str = ""  # 幂等ID
    timestamp: int = 0
