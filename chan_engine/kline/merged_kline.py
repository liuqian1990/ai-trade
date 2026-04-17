"""合并后的K线"""

from dataclasses import dataclass, field

from chan_engine.kline.raw_kline import CKLineUnit


@dataclass
class CMergedKLine:
    """经过包含处理后的K线

    可能由1根或多根原始K线合并而来。
    方向由包含处理时确定:
      - 上升趋势中合并: 取高高+高低 (向上合并)
      - 下降趋势中合并: 取低高+低低 (向下合并)
    """
    timestamp_start: int   # 第一根原始K线的时间戳
    timestamp_end: int     # 最后一根原始K线的时间戳
    high: float
    low: float
    open: float            # 第一根原始K线的开盘价
    close: float           # 最后一根原始K线的收盘价
    volume: float = 0.0
    merged_count: int = 1  # 合并了几根原始K线
    source_indices: list = field(default_factory=list)  # 原始K线索引列表

    @property
    def is_bullish(self) -> bool:
        return self.close >= self.open

    @classmethod
    def from_raw(cls, kline: CKLineUnit, index: int = 0) -> "CMergedKLine":
        """从单根原始K线创建"""
        return cls(
            timestamp_start=kline.timestamp,
            timestamp_end=kline.timestamp,
            high=kline.high,
            low=kline.low,
            open=kline.open,
            close=kline.close,
            volume=kline.volume,
            merged_count=1,
            source_indices=[index],
        )
