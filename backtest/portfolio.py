"""仓位和净值跟踪"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class CPosition:
    """持仓"""
    symbol: str = ""
    side: str = ""         # long/short
    entry_price: float = 0.0
    amount: float = 0.0
    stop_loss: float = 0.0
    take_profit: float = 0.0

    @property
    def notional(self) -> float:
        return self.entry_price * self.amount

    @property
    def is_open(self) -> bool:
        return self.amount > 0


class CPortfolio:
    """组合 — 仓位+净值跟踪"""

    def __init__(self, initial_capital: float = 100000.0) -> None:
        self._initial_capital = initial_capital
        self._cash = initial_capital
        self._position: CPosition | None = None
        self._equity_curve: list[float] = [initial_capital]
        self._trades: list[dict] = []

    @property
    def cash(self) -> float:
        return self._cash

    @property
    def position(self) -> CPosition | None:
        return self._position

    @property
    def equity(self) -> float:
        """当前净值"""
        pos_value = 0.0
        if self._position and self._position.is_open:
            pos_value = self._position.amount * self._current_price(self._position)
        return self._cash + pos_value

    @property
    def equity_curve(self) -> list[float]:
        return self._equity_curve

    @property
    def trades(self) -> list[dict]:
        return self._trades

    def open_position(self, symbol: str, side: str, price: float,
                      amount: float, stop_loss: float = 0.0) -> None:
        """开仓"""
        cost = price * amount
        self._cash -= cost
        self._position = CPosition(
            symbol=symbol, side=side, entry_price=price,
            amount=amount, stop_loss=stop_loss,
        )

    def close_position(self, price: float) -> float:
        """平仓, 返回盈亏"""
        if not self._position or not self._position.is_open:
            return 0.0

        pos = self._position
        proceeds = price * pos.amount
        self._cash += proceeds

        if pos.side == "long":
            pnl = (price - pos.entry_price) * pos.amount
        else:
            pnl = (pos.entry_price - price) * pos.amount

        self._trades.append({
            "symbol": pos.symbol, "side": pos.side,
            "entry": pos.entry_price, "exit": price,
            "amount": pos.amount, "pnl": pnl,
        })
        self._position = None
        return pnl

    def update_equity(self, current_price: float) -> None:
        """更新净值曲线"""
        if self._position and self._position.is_open:
            if self._position.side == "long":
                unrealized = (current_price - self._position.entry_price) * self._position.amount
            else:
                unrealized = (self._position.entry_price - current_price) * self._position.amount
            self._equity_curve.append(self._cash + self._position.entry_price * self._position.amount + unrealized)
        else:
            self._equity_curve.append(self._cash)

    def _current_price(self, pos: CPosition) -> float:
        return pos.entry_price

    @property
    def total_pnl(self) -> float:
        return self._cash - self._initial_capital

    @property
    def max_drawdown(self) -> float:
        """最大回撤 (百分比)"""
        peak = self._equity_curve[0]
        max_dd = 0.0
        for eq in self._equity_curve:
            if eq > peak:
                peak = eq
            dd = (peak - eq) / peak if peak > 0 else 0
            max_dd = max(max_dd, dd)
        return max_dd
