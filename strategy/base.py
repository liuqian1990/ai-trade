"""策略抽象基类"""

from __future__ import annotations

from abc import ABC, abstractmethod

from chan_engine.analyzer import CChanResult
from strategy.signal import CSignal


class CStrategy(ABC):
    """策略抽象基类"""

    @abstractmethod
    def evaluate(self, symbol: str, result: CChanResult, **kwargs) -> list[CSignal]:
        """评估并生成交易信号"""
        ...

    @property
    @abstractmethod
    def name(self) -> str:
        """策略名称"""
        ...
