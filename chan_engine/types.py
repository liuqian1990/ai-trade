"""缠论核心引擎 — 数据类型定义"""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class PriceRange:
    """价格区间"""
    high: float
    low: float

    @property
    def mid(self) -> float:
        return (self.high + self.low) / 2

    @property
    def amplitude(self) -> float:
        return self.high - self.low

    def contains(self, price: float) -> bool:
        return self.low <= price <= self.high

    def overlaps(self, other: "PriceRange") -> bool:
        return self.high >= other.low and self.low <= other.high


@dataclass
class ChanConfig:
    """缠论分析器全局配置"""
    # 笔配置
    stroke_strict: bool = True          # 严格笔模式
    stroke_min_klines: int = 5          # 新笔: 顶底分型间最少K线数
    stroke_allow_sub_peak: bool = True  # 允许次高点/次低点成笔

    # 线段配置
    segment_algo: str = "chan"          # 线段算法: "chan", "break", "1+1"

    # 中枢配置
    pivot_combine: bool = True          # 合并相邻重叠中枢
    pivot_combine_mode: str = "zs"      # 合并模式: "zs"(区间重叠), "peak"(K线重叠)

    # 背驰配置
    divergence_rate: float = 0.9        # MACD面积比阈值 (area2/area1 < rate = 背驰)

    # 买卖点配置
    bsp_enabled: set = field(default_factory=lambda: {
        "1b", "2b", "3b", "1s", "2s", "3s"
    })
