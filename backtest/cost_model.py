"""交易成本模型 — 动态滑点+手续费"""

from __future__ import annotations


class CTradeCost:
    """交易成本计算"""

    def __init__(self, maker_fee: float = 0.0002, taker_fee: float = 0.0004) -> None:
        self.maker_fee = maker_fee
        self.taker_fee = taker_fee

    def calc_fee(self, price: float, amount: float, is_taker: bool = True) -> float:
        rate = self.taker_fee if is_taker else self.maker_fee
        return price * amount * rate


class CDynamicSlippage:
    """动态滑点模型: base + k*ATR% + impact*orderSize"""

    def __init__(
        self,
        base_bps: float = 2.0,
        volatility_multiplier: float = 1.5,
        size_impact_coeff: float = 0.1,
    ) -> None:
        self._base_bps = base_bps
        self._vol_mult = volatility_multiplier
        self._size_coeff = size_impact_coeff

    def calc_slippage(
        self,
        price: float,
        atr_pct: float = 0.0,
        order_size_ratio: float = 0.0,
    ) -> float:
        """计算滑点 (返回价格偏移量)"""
        base = price * self._base_bps / 10000
        vol_component = price * atr_pct * self._vol_mult
        size_component = price * self._size_coeff * order_size_ratio
        return base + vol_component + size_component
