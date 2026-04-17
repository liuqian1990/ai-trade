"""走势分类器 — 根据中枢序列判断走势类型"""

from __future__ import annotations

from chan_engine.enums import TrendType
from chan_engine.pivot.pivot import CPivot
from chan_engine.trend.trend_type import CTrend


class CTrendClassifier:
    """走势分类器

    规则:
    - 0个中枢: 无走势
    - 1个中枢: 盘整
    - 2+中枢:
      - ZG/ZD 逐个升高 → 上涨趋势
      - ZG/ZD 逐个降低 → 下跌趋势
      - 其他 → 盘整
    """

    def classify(self, pivots: list[CPivot]) -> CTrend | None:
        """根据中枢序列判断走势

        Returns:
            CTrend 如果能确定走势，否则 None
        """
        if not pivots:
            return None

        if len(pivots) == 1:
            return CTrend(
                trend_type=TrendType.CONSOLIDATION,
                pivots=pivots,
                index=0,
            )

        # 检查中枢序列是否递增或递减
        zg_ascending = all(
            pivots[i].zg < pivots[i + 1].zg for i in range(len(pivots) - 1)
        )
        zd_ascending = all(
            pivots[i].zd < pivots[i + 1].zd for i in range(len(pivots) - 1)
        )
        zg_descending = all(
            pivots[i].zg > pivots[i + 1].zg for i in range(len(pivots) - 1)
        )
        zd_descending = all(
            pivots[i].zd > pivots[i + 1].zd for i in range(len(pivots) - 1)
        )

        if zg_ascending and zd_ascending:
            trend_type = TrendType.UPTREND
        elif zg_descending and zd_descending:
            trend_type = TrendType.DOWNTREND
        else:
            trend_type = TrendType.CONSOLIDATION

        return CTrend(
            trend_type=trend_type,
            pivots=pivots,
            index=0,
        )
