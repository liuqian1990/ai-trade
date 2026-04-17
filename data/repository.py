"""统一数据访问接口"""

from __future__ import annotations

from data.cache import CDataCache
from data.fetcher import CHistoryFetcher
from data.models import KlineRow
from data.quality import CDataQualityChecker


class CDataRepository:
    """数据仓库 — 统一数据获取 (缓存优先)"""

    def __init__(self) -> None:
        self._fetcher = CHistoryFetcher()
        self._cache = CDataCache()
        self._checker = CDataQualityChecker()

    async def get_klines(
        self,
        symbol: str,
        timeframe: str = "1h",
        since: int | None = None,
        limit: int = 1000,
        force_fetch: bool = False,
    ) -> list[KlineRow]:
        """获取K线数据 (缓存优先)

        1. 先从数据库读取
        2. 如果缓存不足, 从交易所补充
        3. 校验数据质量
        """
        if not force_fetch:
            cached = await self._cache.load_klines(symbol, timeframe, since, limit)
            if len(cached) >= limit:
                return cached

        # 从交易所获取
        rows = await self._fetcher.fetch_ohlcv(symbol, timeframe, since, limit)

        # 校验质量
        report = self._checker.check(rows)
        if not report.is_ok:
            # 有问题但仍然返回数据, 记录问题
            pass

        # 缓存到数据库
        if rows:
            await self._cache.save_klines(rows)

        return rows

    async def close(self) -> None:
        await self._fetcher.close()
