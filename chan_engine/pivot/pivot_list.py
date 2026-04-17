"""中枢列表管理 — 构建+延伸+脱离检测"""

from __future__ import annotations

from chan_engine.pivot.pivot import CPivot
from chan_engine.pivot.pivot_config import CPivotConfig
from chan_engine.stroke.stroke import CStroke


class CPivotList:
    """中枢列表 — 从笔序列中检测中枢

    算法:
    1. 每取3笔检查重叠区间 → 构建候选中枢
    2. 后续笔尝试延伸(有重叠)或确认脱离
    3. 脱离后的中枢确认完成
    """

    def __init__(self, config: CPivotConfig | None = None) -> None:
        self._config = config or CPivotConfig()
        self._pivots: list[CPivot] = []

    @property
    def pivots(self) -> list[CPivot]:
        return self._pivots

    def detect(self, strokes: list[CStroke]) -> list[CPivot]:
        """从笔序列检测所有中枢"""
        self._pivots.clear()
        if len(strokes) < self._config.min_strokes:
            return self._pivots

        i = 0
        while i <= len(strokes) - self._config.min_strokes:
            # 取 min_strokes 笔检查重叠
            window = strokes[i : i + self._config.min_strokes]
            pivot = CPivot.from_strokes(window, len(self._pivots))

            if not pivot.is_valid:
                i += 1
                continue

            # 尝试延伸
            j = i + self._config.min_strokes
            while j < len(strokes):
                if pivot.try_extend(strokes[j]):
                    j += 1
                else:
                    break

            pivot.is_confirmed = True
            self._pivots.append(pivot)
            i = j  # 跳到脱离位置

        return self._pivots
