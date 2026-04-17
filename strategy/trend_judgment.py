"""趋势四维判断 — 方向/阶段/能量/级别"""

from __future__ import annotations

from dataclasses import dataclass

from chan_engine.enums import Direction, TrendType


@dataclass
class CTrendJudgment:
    """趋势四维判断结果

    四维:
    1. direction: 方向 (UP/DOWN/NEUTRAL)
    2. stage: 阶段 (NON_FINAL/FINAL) — 是否处于趋势末期
    3. energy: 能量评分 (0-10) — <6 不交易
    4. level: 级别 (MAJOR/CURRENT/MINOR) — 趋势级别
    """
    direction: str = "NEUTRAL"       # UP/DOWN/NEUTRAL
    stage: str = "NON_FINAL"         # NON_FINAL/FINAL
    energy: float = 0.0              # 0-10
    level: str = "CURRENT"           # MAJOR/CURRENT/MINOR

    @property
    def is_tradable(self) -> bool:
        """是否可交易: 能量>=6 且 方向明确"""
        return self.energy >= 6.0 and self.direction != "NEUTRAL"

    @property
    def is_final_stage(self) -> bool:
        return self.stage == "FINAL"

    @property
    def summary(self) -> str:
        return f"{self.direction}/{self.stage}/E{self.energy:.1f}/{self.level}"
