"""数据缓存 — PostgreSQL 读写 klines"""

from __future__ import annotations

from data.db import execute, execute_many, fetch, fetchval
from data.models import KlineRow


class CDataCache:
    """K线数据缓存 — PostgreSQL 读写"""

    @staticmethod
    async def save_klines(rows: list[KlineRow]) -> int:
        """批量保存K线数据 (UPSERT)"""
        if not rows:
            return 0

        args = [
            (
                r.symbol, r.timeframe, r.timestamp,
                r.open, r.high, r.low, r.close, r.volume,
            )
            for r in rows
        ]

        await execute_many("""
            INSERT INTO klines (symbol, timeframe, timestamp, open, high, low, close, volume)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
            ON CONFLICT (symbol, timeframe, timestamp)
            DO UPDATE SET open = EXCLUDED.open, high = EXCLUDED.high,
                          low = EXCLUDED.low, close = EXCLUDED.close,
                          volume = EXCLUDED.volume
        """, args)

        return len(args)

    @staticmethod
    async def load_klines(
        symbol: str,
        timeframe: str,
        since: int | None = None,
        limit: int = 1000,
    ) -> list[KlineRow]:
        """读取K线数据"""
        if since:
            rows = await fetch(
                """SELECT symbol, timeframe, timestamp, open, high, low, close, volume
                   FROM klines
                   WHERE symbol = $1 AND timeframe = $2 AND timestamp >= $3
                   ORDER BY timestamp ASC LIMIT $4""",
                symbol, timeframe, since, limit,
            )
        else:
            rows = await fetch(
                """SELECT symbol, timeframe, timestamp, open, high, low, close, volume
                   FROM klines
                   WHERE symbol = $1 AND timeframe = $2
                   ORDER BY timestamp ASC LIMIT $3""",
                symbol, timeframe, limit,
            )

        return [
            KlineRow(
                symbol=r["symbol"],
                timeframe=r["timeframe"],
                timestamp=r["timestamp"],
                open=float(r["open"]),
                high=float(r["high"]),
                low=float(r["low"]),
                close=float(r["close"]),
                volume=float(r["volume"]),
            )
            for r in rows
        ]

    @staticmethod
    async def get_latest_timestamp(symbol: str, timeframe: str) -> int | None:
        """获取最新K线时间戳"""
        return await fetchval(
            """SELECT MAX(timestamp) FROM klines
               WHERE symbol = $1 AND timeframe = $2""",
            symbol, timeframe,
        )
