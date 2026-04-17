"""实时模式 — 过滤未确认结构"""

from __future__ import annotations

from chan_engine.analyzer import CChanAnalyzer, CChanResult


class CRealtimeMode:
    """严格实时模式 — 只使用已确认的结构

    已确认: 至少经过1根后续K线验证
    未确认: 最后一根K线产生的结构 (可能是暂时的)
    """

    def __init__(self, analyzer: CChanAnalyzer) -> None:
        self._analyzer = analyzer
        self._last_snapshot: CChanResult | None = None

    def get_confirmed(self) -> CChanResult:
        """获取已确认的结构

        排除最后一根K线产生的变化。
        """
        current = self._analyzer._snapshot()

        if self._last_snapshot is None:
            self._last_snapshot = current
            return current

        # 使用上一次快照作为已确认结果
        confirmed = self._last_snapshot
        self._last_snapshot = current
        return confirmed

    def update(self) -> CChanResult:
        """更新快照并返回已确认结果"""
        return self.get_confirmed()
