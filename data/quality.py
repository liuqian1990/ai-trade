"""数据质量校验 — 异常价格/时间缺口检测"""

from __future__ import annotations

from dataclasses import dataclass

from data.models import KlineRow


@dataclass
class QualityReport:
    """数据质量报告"""
    total_rows: int = 0
    invalid_rows: int = 0
    time_gaps: int = 0
    price_spikes: int = 0
    issues: list[str] = None

    def __post_init__(self):
        if self.issues is None:
            self.issues = []

    @property
    def is_ok(self) -> bool:
        return self.invalid_rows == 0 and self.time_gaps == 0


class CDataQualityChecker:
    """K线数据质量校验器"""

    def __init__(
        self,
        spike_threshold: float = 0.5,    # 单根K线涨幅>50%视为异常
        gap_multiplier: float = 3.0,      # 时间缺口>3倍周期视为异常
    ) -> None:
        self._spike_threshold = spike_threshold
        self._gap_multiplier = gap_multiplier

    def check(self, rows: list[KlineRow]) -> QualityReport:
        """校验K线数据质量"""
        report = QualityReport(total_rows=len(rows))

        if not rows:
            report.issues.append("空数据集")
            return report

        # 预期时间间隔 (从第一对K线推算)
        expected_gap = 0
        if len(rows) >= 2:
            expected_gap = rows[1].timestamp - rows[0].timestamp

        for i, row in enumerate(rows):
            # 1. 基础合法性
            if row.high < row.low:
                report.invalid_rows += 1
                report.issues.append(
                    f"行{i}: high({row.high}) < low({row.low})"
                )
                continue

            if row.open <= 0 or row.close <= 0:
                report.invalid_rows += 1
                report.issues.append(f"行{i}: 价格<=0")
                continue

            # 2. 价格异常波动
            if row.open > 0:
                change = abs(row.close - row.open) / row.open
                if change > self._spike_threshold:
                    report.price_spikes += 1

            # 3. 时间缺口
            if expected_gap > 0 and i > 0:
                actual_gap = rows[i].timestamp - rows[i - 1].timestamp
                if actual_gap > expected_gap * self._gap_multiplier:
                    report.time_gaps += 1
                    report.issues.append(
                        f"行{i}: 时间缺口 {actual_gap/60000:.0f}min "
                        f"(预期 {expected_gap/60000:.0f}min)"
                    )

        return report
