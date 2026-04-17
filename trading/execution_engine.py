"""执行引擎 — 重试/超时/状态校验"""

from __future__ import annotations

import asyncio

from trading.exchange_client import CExchangeClient
from trading.order import COrder


class CExecutionEngine:
    """执行引擎 — 可靠执行交易"""

    def __init__(
        self,
        max_retries: int = 3,
        timeout_ms: int = 10000,
    ) -> None:
        self._client = CExchangeClient()
        self._max_retries = max_retries
        self._timeout_ms = timeout_ms

    async def execute(self, order: COrder) -> COrder:
        """执行订单 (带重试)"""
        last_error = None

        for attempt in range(self._max_retries):
            try:
                result = await asyncio.wait_for(
                    self._client.create_order(order),
                    timeout=self._timeout_ms / 1000,
                )
                return result
            except Exception as e:
                last_error = e
                if attempt < self._max_retries - 1:
                    await asyncio.sleep(1 * (attempt + 1))  # 退避

        raise RuntimeError(f"订单执行失败 ({self._max_retries}次重试): {last_error}")

    async def close(self) -> None:
        await self._client.close()
