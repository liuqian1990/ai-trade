"""模拟盘券商"""

from __future__ import annotations

from trading.order import COrder


class CPaperBroker:
    """模拟盘 — 不连接真实交易所"""

    def __init__(self, initial_capital: float = 100000.0) -> None:
        self._cash = initial_capital
        self._positions: dict[str, float] = {}  # symbol → amount
        self._orders: list[COrder] = []

    @property
    def cash(self) -> float:
        return self._cash

    def submit_order(self, order: COrder) -> COrder:
        """提交订单 (立即成交)"""
        if order.side == "buy":
            cost = order.price * order.amount
            self._cash -= cost
            self._positions[order.symbol] = self._positions.get(order.symbol, 0) + order.amount
        elif order.side == "sell":
            amount = min(order.amount, self._positions.get(order.symbol, 0))
            proceeds = order.price * amount
            self._cash += proceeds
            self._positions[order.symbol] = self._positions.get(order.symbol, 0) - amount

        order.filled = order.amount
        order.status = "filled"
        self._orders.append(order)
        return order

    def get_position(self, symbol: str) -> float:
        return self._positions.get(symbol, 0)
