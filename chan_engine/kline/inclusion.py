"""K线包含关系检测与合并 — 纯函数"""

from chan_engine.kline.merged_kline import CMergedKLine
from chan_engine.kline.raw_kline import CKLineUnit


def check_inclusion(k1: CMergedKLine, k2: CMergedKLine) -> bool:
    """判断两根K线是否存在包含关系

    包含关系: 一根K线的高低范围完全包含另一根
    即: k1.high >= k2.high AND k1.low <= k2.low
    或者: k2.high >= k1.high AND k2.low <= k1.low
    """
    return (k1.high >= k2.high and k1.low <= k2.low) or \
           (k2.high >= k1.high and k2.low <= k1.low)


def merge_up(k1: CMergedKLine, k2: CMergedKLine) -> CMergedKLine:
    """向上合并 — 取高高、高低

    上升趋势中的包含合并: 新K线取两者中较高的high和较高的low。
    """
    return CMergedKLine(
        timestamp_start=k1.timestamp_start,
        timestamp_end=k2.timestamp_end,
        high=max(k1.high, k2.high),
        low=max(k1.low, k2.low),
        open=k1.open,
        close=k2.close,
        volume=k1.volume + k2.volume,
        merged_count=k1.merged_count + k2.merged_count,
        source_indices=k1.source_indices + k2.source_indices,
    )


def merge_down(k1: CMergedKLine, k2: CMergedKLine) -> CMergedKLine:
    """向下合并 — 取低高、低低

    下降趋势中的包含合并: 新K线取两者中较低的high和较低的low。
    """
    return CMergedKLine(
        timestamp_start=k1.timestamp_start,
        timestamp_end=k2.timestamp_end,
        high=min(k1.high, k2.high),
        low=min(k1.low, k2.low),
        open=k1.open,
        close=k2.close,
        volume=k1.volume + k2.volume,
        merged_count=k1.merged_count + k2.merged_count,
        source_indices=k1.source_indices + k2.source_indices,
    )
