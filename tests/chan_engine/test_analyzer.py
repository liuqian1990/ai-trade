"""分析器集成测试 — K线→买卖点全链路"""

import pytest

from chan_engine.analyzer import CChanAnalyzer
from chan_engine.enums import Direction, FractalType, TrendType
from chan_engine.kline.raw_kline import CKLineUnit


def make_wave_klines(n_waves: int = 4) -> list[CKLineUnit]:
    """生成有明确顶底分型的波浪K线序列

    每个波浪: 上升5根 + 下降5根, 高点和低点交替变化
    """
    klines: list[CKLineUnit] = []
    base = 100
    ts = 0

    for wave in range(n_waves):
        # 上升段 (5根)
        for i in range(5):
            price = base + i * 3
            klines.append(CKLineUnit(
                timestamp=ts, open=price, high=price + 2,
                low=price - 1, close=price + 1, volume=100,
            ))
            ts += 3600000
        base += 10  # 每波上升

        # 下降段 (5根)
        for i in range(5):
            price = base - i * 3
            klines.append(CKLineUnit(
                timestamp=ts, open=price, high=price + 1,
                low=price - 2, close=price - 1, volume=100,
            ))
            ts += 3600000
        base -= 5  # 每波回调一半

    return klines


class TestCChanAnalyzer:
    def test_empty(self):
        """空分析器"""
        a = CChanAnalyzer()
        assert len(a.merged_klines) == 0
        assert len(a.fractals) == 0
        assert len(a.strokes) == 0

    def test_single_kline(self):
        """单根K线"""
        a = CChanAnalyzer()
        k = CKLineUnit(timestamp=0, open=100, high=105, low=95, close=102, volume=100)
        result = a.process_kline(k)
        assert result.merged_count == 1

    def test_batch_processing(self):
        """批量处理"""
        klines = make_wave_klines(3)
        a = CChanAnalyzer()
        result = a.process_batch(klines)
        assert result.merged_count > 0
        assert len(a.merged_klines) > 0

    def test_wave_produces_fractals(self):
        """波浪K线应产生分型"""
        klines = make_wave_klines(3)
        a = CChanAnalyzer()
        a.process_batch(klines)
        # 波浪序列应产生顶底分型
        assert len(a.fractals) > 0

    def test_incremental_equals_batch(self):
        """增量处理与批量处理结果一致"""
        klines = make_wave_klines(3)

        # 批量
        a1 = CChanAnalyzer()
        r1 = a1.process_batch(klines)

        # 增量
        a2 = CChanAnalyzer()
        for k in klines:
            a2.process_kline(k)

        assert len(a1.merged_klines) == len(a2.merged_klines)
        for m1, m2 in zip(a1.merged_klines, a2.merged_klines):
            assert m1.high == m2.high
            assert m1.low == m2.low

    def test_result_snapshot(self):
        """结果快照包含所有字段"""
        klines = make_wave_klines(2)
        a = CChanAnalyzer()
        result = a.process_batch(klines)
        assert hasattr(result, "merged_count")
        assert hasattr(result, "fractals")
        assert hasattr(result, "strokes")
        assert hasattr(result, "segments")
        assert hasattr(result, "pivots")
        assert hasattr(result, "trend")
        assert hasattr(result, "divergences")
        assert hasattr(result, "bs_points")
