"""交易所客户端 — ccxt封装"""

from __future__ import annotations

import ccxt.async_support as ccxt

from config.settings import settings
from trading.order import COrder


class CExchangeClient:
    """交易所客户端 — Binance + OKX"""

    def __init__(self) -> None:
        self._exchange: ccxt.Exchange | None = None

    async def _get_exchange(self) -> ccxt.Exchange:
        if self._exchange is None:
            api_config = settings.exchange_api_config
            exchange_class = getattr(ccxt, settings.exchange_id)
            self._exchange = exchange_class({
                "apiKey": api_config.get("api_key", ""),
                "secret": api_config.get("secret", ""),
                "password": api_config.get("password", ""),
                "enableRateLimit": True,
            })
        return self._exchange

    async def create_order(self, order: COrder) -> COrder:
        """提交订单到交易所"""
        exchange = await self._get_exchange()
        result = await exchange.create_order(
            symbol=order.symbol,
            type=order.type,
            side=order.side,
            amount=order.amount,
            price=order.price if order.type == "limit" else None,
            params={"clientOrderId": order.client_order_id} if order.client_order_id else {},
        )
        order.id = result.get("id", "")
        order.filled = result.get("filled", 0)
        order.status = result.get("status", "pending")
        return order

    async def cancel_order(self, order_id: str, symbol: str) -> None:
        exchange = await self._get_exchange()
        await exchange.cancel_order(order_id, symbol)

    async def get_balance(self) -> dict:
        exchange = await self._get_exchange()
        balance = await exchange.fetch_balance()
        return balance

    async def close(self) -> None:
        if self._exchange:
            await self._exchange.close()
            self._exchange = None
