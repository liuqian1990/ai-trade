"""历史数据获取 — ccxt async fetch_ohlcv"""

from __future__ import annotations

import asyncio
from datetime import datetime

import ccxt.async_support as ccxt

from config.settings import settings
from data.models import KlineRow


class CHistoryFetcher:
    """历史K线数据获取器"""

    def __init__(self) -> None:
        self._exchange: ccxt.Exchange | None = None

    async def _get_exchange(self) -> ccxt.Exchange:
        """获取交易所实例 (惰性创建)"""
        if self._exchange is None:
            api_config = settings.exchange_api_config
            exchange_class = getattr(ccxt, settings.exchange_id)
            self._exchange = exchange_class({
                "apiKey": api_config.get("api_key", ""),
                "secret": api_config.get("secret", ""),
                "enableRateLimit": True,
            })
        return self._exchange

    async def fetch_ohlcv(
        self,
        symbol: str,
        timeframe: str = "1h",
        since: int | None = None,
        limit: int = 1000,
    ) -> list[KlineRow]:
        """获取历史K线数据

        Args:
            symbol: 交易对, 如 "BTC/USDT"
            timeframe: 时间周期, 如 "1h", "15m"
            since: 起始时间戳 (ms)
            limit: 单次请求最大数量

        Returns:
            KlineRow 列表
        """
        exchange = await self._get_exchange()
        ohlcv = await exchange.fetch_ohlcv(
            symbol, timeframe, since=since, limit=limit
        )

        rows: list[KlineRow] = []
        for candle in ohlcv:
            rows.append(KlineRow(
                symbol=symbol,
                timeframe=timeframe,
                timestamp=int(candle[0]),
                open=float(candle[1]),
                high=float(candle[2]),
                low=float(candle[3]),
                close=float(candle[4]),
                volume=float(candle[5]),
            ))
        return rows

    async def fetch_history(
        self,
        symbol: str,
        timeframe: str = "1h",
        start_date: datetime | None = None,
        end_date: datetime | None = None,
    ) -> list[KlineRow]:
        """分页获取完整历史数据"""
        exchange = await self._get_exchange()
        all_rows: list[KlineRow] = []

        since = int(start_date.timestamp() * 1000) if start_date else None
        end_ts = int(end_date.timestamp() * 1000) if end_date else None

        while True:
            batch = await self.fetch_ohlcv(
                symbol, timeframe, since=since, limit=1000
            )
            if not batch:
                break

            # 过滤结束时间
            if end_ts:
                batch = [r for r in batch if r.timestamp <= end_ts]

            all_rows.extend(batch)

            if len(batch) < 1000:
                break

            # 下一页起始 = 最后一根K线时间 + 1
            since = batch[-1].timestamp + 1

            # 限速
            await asyncio.sleep(exchange.rateLimit / 1000)

        return all_rows

    async def close(self) -> None:
        """关闭交易所连接"""
        if self._exchange is not None:
            await self._exchange.close()
            self._exchange = None
