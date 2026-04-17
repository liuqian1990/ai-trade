"""模拟券商 — 含动态滑点+手续费"""

from __future__ import annotations

from backtest.cost_model import CDynamicSlippage, CTradeCost
from backtest.portfolio import CPortfolio


class CSimulatedBroker:
    """模拟券商 — 模拟真实交易环境"""

    def __init__(
        self,
        portfolio: CPortfolio,
        slippage: CDynamicSlippage | None = None,
        cost: CTradeCost | None = None,
    ) -> None:
        self._portfolio = portfolio
        self._slippage = slippage or CDynamicSlippage()
        self._cost = cost or CTradeCost()

    def buy(self, symbol: str, price: float, amount: float,
            atr_pct: float = 0.0, stop_loss: float = 0.0) -> dict:
        """模拟买入"""
        slip = self._slippage.calc_slippage(price, atr_pct, 0.0)
        fill_price = price + slip
        fee = self._cost.calc_fee(fill_price, amount, is_taker=True)

        self._portfolio.open_position(symbol, "long", fill_price, amount, stop_loss)
        self._portfolio._cash -= fee

        return {"fill_price": fill_price, "fee": fee, "slippage": slip}

    def sell(self, price: float, atr_pct: float = 0.0) -> dict:
        """模拟卖出 (平仓)"""
        slip = self._slippage.calc_slippage(price, atr_pct, 0.0)
        fill_price = price - slip

        pos = self._portfolio.position
        amount = pos.amount if pos else 0
        fee = self._cost.calc_fee(fill_price, amount, is_taker=True)

        pnl = self._portfolio.close_position(fill_price)
        self._portfolio._cash -= fee

        return {"fill_price": fill_price, "fee": fee, "pnl": pnl, "slippage": slip}
