"""趋势能量评分 — 综合MACD/均线/成交量/中枢"""

from __future__ import annotations


class CTrendEnergyScorer:
    """趋势能量评分器 (0-10)

    评分维度:
    - MACD方向 (0-2.5)
    - 均线排列 (0-2.5)
    - 成交量趋势 (0-2.5)
    - 中枢突破 (0-2.5)
    """

    def score(
        self,
        macd_hist: list[float] | None = None,
        ema_fast: list[float] | None = None,
        ema_slow: list[float] | None = None,
        volume: list[float] | None = None,
        pivot_breakout: bool = False,
    ) -> float:
        """计算趋势能量评分"""
        total = 0.0

        # MACD方向
        if macd_hist and len(macd_hist) >= 3:
            recent = [h for h in macd_hist[-3:] if h == h]  # filter NaN
            if recent:
                if all(h > 0 for h in recent):
                    total += 2.5
                elif all(h < 0 for h in recent):
                    total += 2.5
                elif recent[-1] > recent[-2]:
                    total += 1.5
                else:
                    total += 0.5

        # 均线排列
        if ema_fast and ema_slow and len(ema_fast) >= 1 and len(ema_slow) >= 1:
            f_last = ema_fast[-1]
            s_last = ema_slow[-1]
            if f_last == f_last and s_last == s_last:  # not NaN
                if abs(f_last - s_last) / max(s_last, 0.01) > 0.02:
                    total += 2.5  # 明显分离
                elif f_last != s_last:
                    total += 1.5  # 同向

        # 成交量趋势
        if volume and len(volume) >= 5:
            avg_recent = sum(volume[-3:]) / 3
            avg_prior = sum(volume[-5:-2]) / 3
            if avg_prior > 0 and avg_recent > avg_prior * 1.2:
                total += 2.5  # 放量
            elif avg_recent > 0:
                total += 1.0

        # 中枢突破
        if pivot_breakout:
            total += 2.5

        return min(total, 10.0)
