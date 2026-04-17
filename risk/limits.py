"""组合级限制"""

from __future__ import annotations


class CLimits:
    """组合级限制"""

    def __init__(
        self,
        max_position_pct: float = 0.10,
        max_total_exposure: float = 0.30,
        max_correlation_same_dir: float = 0.50,
    ) -> None:
        self.max_position_pct = max_position_pct
        self.max_total_exposure = max_total_exposure
        self.max_correlation_same_dir = max_correlation_same_dir

    def check_position_size(self, position_value: float, equity: float) -> bool:
        """检查单笔仓位是否超限"""
        if equity <= 0:
            return False
        return position_value / equity <= self.max_position_pct

    def check_total_exposure(self, total_exposure: float, equity: float) -> bool:
        """检查总暴露是否超限"""
        if equity <= 0:
            return False
        return total_exposure / equity <= self.max_total_exposure
