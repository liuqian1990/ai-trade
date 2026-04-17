"""市场状态检测 — TRENDING/RANGING/HIGH_VOL/QUIET"""

from __future__ import annotations

from chan_engine.pivot.pivot import CPivot
from chan_engine.stroke.stroke import CStroke


class CMarketRegimeDetector:
    """市场状态检测器"""

    def detect(
        self,
        pivots: list[CPivot],
        strokes: list[CStroke] | None = None,
        atr_pct: float = 0.0,
    ) -> str:
        """检测当前市场状态

        Returns:
            TRENDING / RANGING / HIGH_VOL / QUIET
        """
        if not strokes or len(strokes) < 3:
            return "QUIET"

        # 高波动: ATR% > 3%
        if atr_pct > 0.03:
            return "HIGH_VOL"

        # 有中枢且最近未脱离 → 震荡
        if pivots:
            last_pivot = pivots[-1]
            if strokes:
                last_stroke = strokes[-1]
                if not last_pivot.is_exited_up(last_stroke) and \
                   not last_pivot.is_exited_down(last_stroke):
                    return "RANGING"

        # 默认趋势
        return "TRENDING"
