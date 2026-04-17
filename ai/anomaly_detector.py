"""异常检测器 — 结构/波动率/成交量异常"""

from __future__ import annotations


class CAnomalyDetector:
    """异常检测器 — 检测市场异常情况"""

    def detect_price_anomaly(
        self,
        current_price: float,
        prev_price: float,
        atr: float,
        threshold: float = 3.0,
    ) -> tuple[bool, str]:
        """价格异常: 单根K线涨跌超过 threshold * ATR"""
        change = abs(current_price - prev_price)
        if atr > 0 and change > threshold * atr:
            return True, f"价格异常: {change:.2f} > {threshold}*ATR({atr:.2f})"
        return False, ""

    def detect_volume_anomaly(
        self,
        current_volume: float,
        avg_volume: float,
        threshold: float = 5.0,
    ) -> tuple[bool, str]:
        """成交量异常: 当前量 > threshold * 平均量"""
        if avg_volume > 0 and current_volume > threshold * avg_volume:
            return True, f"成交量异常: {current_volume:.0f} > {threshold}*avg({avg_volume:.0f})"
        return False, ""

    def detect_structure_anomaly(
        self,
        stroke_count: int,
        expected_min: int = 5,
    ) -> tuple[bool, str]:
        """结构异常: 笔数过少(数据不足)"""
        if stroke_count < expected_min:
            return True, f"结构异常: 仅{stroke_count}笔 (最少{expected_min})"
        return False, ""
