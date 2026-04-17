"""回测引擎 — 强制增量模式"""

from __future__ import annotations

from chan_engine.analyzer import CChanAnalyzer
from chan_engine.kline.raw_kline import CKLineUnit
from backtest.broker import CSimulatedBroker
from backtest.portfolio import CPortfolio
from strategy.decision_engine import CDecisionEngine
from strategy.signal import CSignal


class CBacktestEngine:
    """回测引擎 — 逐根K线增量处理"""

    def __init__(self, initial_capital: float = 100000.0) -> None:
        self._analyzer = CChanAnalyzer()
        self._portfolio = CPortfolio(initial_capital)
        self._broker = CSimulatedBroker(self._portfolio)
        self._decision = CDecisionEngine()
        self._bar_index = 0

    def run(self, klines: list[CKLineUnit]) -> dict:
        """运行回测

        Args:
            klines: 原始K线序列

        Returns:
            回测结果 dict
        """
        for kline in klines:
            # 1. 增量分析
            result = self._analyzer.process_kline(kline)

            # 2. 更新净值
            self._portfolio.update_equity(kline.close)

            # 3. 检查止损
            if self._portfolio.position and self._portfolio.position.is_open:
                pos = self._portfolio.position
                if pos.stop_loss > 0:
                    if pos.side == "long" and kline.low <= pos.stop_loss:
                        self._broker.sell(pos.stop_loss)
                    elif pos.side == "short" and kline.high >= pos.stop_loss:
                        self._broker.sell(pos.stop_loss)

            # 4. 决策
            if not self._portfolio.position or not self._portfolio.position.is_open:
                signals = self._decision.process(
                    symbol="BTC/USDT",
                    result=result,
                    current_bar=self._bar_index,
                )
                for sig in signals:
                    if sig.is_buy:
                        amount = self._portfolio.cash * 0.1 / sig.price  # 10%仓位
                        if amount > 0:
                            self._broker.buy(sig.symbol, sig.price, amount)
                            break

            self._bar_index += 1

        return self._results()

    def _results(self) -> dict:
        """生成回测结果"""
        equity = self._portfolio.equity_curve
        return {
            "initial_capital": equity[0] if equity else 0,
            "final_equity": equity[-1] if equity else 0,
            "total_pnl": self._portfolio.total_pnl,
            "max_drawdown": self._portfolio.max_drawdown,
            "total_trades": len(self._portfolio.trades),
            "trades": self._portfolio.trades,
            "equity_curve": equity,
        }
