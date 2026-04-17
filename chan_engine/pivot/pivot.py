"""中枢数据结构"""

from __future__ import annotations

from dataclasses import dataclass, field

from chan_engine.stroke.stroke import CStroke


@dataclass
class CPivot:
    """中枢 — 由至少3笔重叠区间构成的价格震荡区域

    ZG (中枢上沿) = min(前3笔 high)
    ZD (中枢下沿) = max(前3笔 low)
    GG (最高点)   = max(所有参与笔 high)
    DD (最低点)   = min(所有参与笔 low)
    """
    start_stroke: CStroke      # 第一笔
    end_stroke: CStroke        # 最后一笔
    zg: float                  # 中枢上沿
    zd: float                  # 中枢下沿
    gg: float                  # 最高点
    dd: float                  # 最低点
    is_confirmed: bool = False # 是否已确认(3笔后)
    index: int = 0             # 中枢序号
    strokes: list = field(default_factory=list)  # 参与的笔列表

    @property
    def is_valid(self) -> bool:
        """有效中枢: ZD < ZG"""
        return self.zd < self.zg

    @property
    def range_height(self) -> float:
        """中枢高度"""
        return self.zg - self.zd

    def contains_price(self, price: float) -> bool:
        """价格是否在中枢内"""
        return self.zd <= price <= self.zg

    @classmethod
    def from_strokes(cls, strokes: list[CStroke], index: int = 0) -> "CPivot":
        """从笔列表构建中枢"""
        n = min(3, len(strokes))
        first_3 = strokes[:n]

        zg = min(s.high for s in first_3)
        zd = max(s.low for s in first_3)
        gg = max(s.high for s in strokes)
        dd = min(s.low for s in strokes)

        return cls(
            start_stroke=strokes[0],
            end_stroke=strokes[-1],
            zg=zg,
            zd=zd,
            gg=gg,
            dd=dd,
            is_confirmed=len(strokes) >= 3,
            index=index,
            strokes=list(strokes),
        )

    def try_extend(self, stroke: CStroke) -> bool:
        """尝试延伸中枢: 新笔与中枢有重叠则延伸

        Returns:
            True 如果延伸成功
        """
        # 新笔与中枢重叠: 笔的区间与 [ZD, ZG] 有交集
        if stroke.low <= self.zg and stroke.high >= self.zd:
            self.end_stroke = stroke
            self.strokes.append(stroke)
            self.gg = max(self.gg, stroke.high)
            self.dd = min(self.dd, stroke.low)
            return True
        return False

    def is_exited_up(self, stroke: CStroke) -> bool:
        """笔向上脱离中枢: 笔的低点 > ZG"""
        return stroke.low > self.zg

    def is_exited_down(self, stroke: CStroke) -> bool:
        """笔向下脱离中枢: 笔的高点 < ZD"""
        return stroke.high < self.zd
