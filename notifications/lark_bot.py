"""飞书/Lark机器人通知"""

from __future__ import annotations

import json
import aiohttp

from config.settings import settings


class CLarkBot:
    """飞书机器人 — 发送交易通知"""

    def __init__(self) -> None:
        self._webhook_url = settings.lark_webhook_url

    async def send_message(self, title: str, content: str) -> bool:
        """发送文本消息"""
        if not self._webhook_url:
            return False

        payload = {
            "msg_type": "interactive",
            "card": {
                "header": {
                    "title": {"tag": "plain_text", "content": title},
                },
                "elements": [
                    {"tag": "markdown", "content": content},
                ],
            },
        }

        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    self._webhook_url,
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=10),
                ) as resp:
                    return resp.status == 200
        except Exception:
            return False

    async def send_trade_signal(self, signal: dict) -> bool:
        """发送交易信号通知"""
        title = f"交易信号: {signal.get('bsp_type', '')}"
        content = (
            f"**交易对**: {signal.get('symbol', '')}\n"
            f"**方向**: {signal.get('direction', '')}\n"
            f"**价格**: {signal.get('price', 0):.2f}\n"
            f"**置信度**: {signal.get('confidence', 0):.2f}\n"
            f"**能量**: {signal.get('energy_score', 0):.1f}\n"
            f"**市场状态**: {signal.get('market_regime', '')}"
        )
        return await self.send_message(title, content)

    async def send_risk_alert(self, reason: str) -> bool:
        """发送风控警报"""
        title = "风控警报"
        content = f"**触发原因**: {reason}\n**建议**: 暂停交易, 检查市场状况"
        return await self.send_message(title, content)
