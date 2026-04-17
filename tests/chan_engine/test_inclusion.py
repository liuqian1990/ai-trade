"""K线包含处理测试 — 覆盖所有边界情况"""

import pytest

from chan_engine.enums import Direction
from chan_engine.kline.inclusion import check_inclusion, merge_down, merge_up
from chan_engine.kline.kline_manager import CKLineManager
from chan_engine.kline.merged_kline import CMergedKLine
from chan_engine.kline.raw_kline import CKLineUnit


# ── 辅助函数 ──


def kline(
    high: float, low: float, open_: float = 0.0, close: float = 0.0, ts: int = 0
) -> CKLineUnit:
    """快速创建原始K线"""
    return CKLineUnit(
        timestamp=ts, open=open_ or low, high=high, low=low, close=close or high
    )


def merged(high: float, low: float) -> CMergedKLine:
    """快速创建合并K线(不含关系检测用)"""
    return CMergedKLine(
        timestamp_start=0, timestamp_end=0, high=high, low=low, open=low, close=high
    )


# ── check_inclusion 测试 ──


class TestCheckInclusion:
    def test_no_inclusion_independent(self):
        """不重叠的两根K线 → 无包含"""
        k1 = merged(110, 100)
        k2 = merged(95, 85)
        assert check_inclusion(k1, k2) is False

    def test_no_inclusion_partial_overlap(self):
        """部分重叠但互不包含 → 无包含"""
        k1 = merged(110, 100)
        k2 = merged(105, 95)
        assert check_inclusion(k1, k2) is False

    def test_k1_contains_k2(self):
        """k1 完全包含 k2 → 有包含"""
        k1 = merged(110, 90)
        k2 = merged(105, 95)
        assert check_inclusion(k1, k2) is True

    def test_k2_contains_k1(self):
        """k2 完全包含 k1 → 有包含"""
        k1 = merged(105, 95)
        k2 = merged(110, 90)
        assert check_inclusion(k1, k2) is True

    def test_equal_range(self):
        """高低完全相同 → 有包含"""
        k1 = merged(100, 90)
        k2 = merged(100, 90)
        assert check_inclusion(k1, k2) is True

    def test_same_high_k1_wider(self):
        """high 相同, k1 的 low 更低 → 有包含"""
        k1 = merged(100, 80)
        k2 = merged(100, 90)
        assert check_inclusion(k1, k2) is True


# ── merge_up 测试 ──


class TestMergeUp:
    def test_takes_higher_high_higher_low(self):
        """向上合并取较高的 high 和较高的 low"""
        k1 = merged(110, 100)
        k2 = merged(105, 98)
        result = merge_up(k1, k2)
        assert result.high == 110
        assert result.low == 100  # max(100, 98)

    def test_preserves_timestamps(self):
        """合并后保留首尾时间戳"""
        k1 = CMergedKLine(
            timestamp_start=100, timestamp_end=200, high=110, low=100, open=100, close=110
        )
        k2 = CMergedKLine(
            timestamp_start=300, timestamp_end=400, high=105, low=98, open=98, close=105
        )
        result = merge_up(k1, k2)
        assert result.timestamp_start == 100
        assert result.timestamp_end == 400

    def test_accumulates_volume(self):
        """合并后成交量累加"""
        k1 = CMergedKLine(
            timestamp_start=0, timestamp_end=0, high=110, low=100, open=100, close=110, volume=50.0
        )
        k2 = CMergedKLine(
            timestamp_start=0, timestamp_end=0, high=105, low=98, open=98, close=105, volume=30.0
        )
        result = merge_up(k1, k2)
        assert result.volume == 80.0

    def test_accumulates_merged_count(self):
        """合并计数累加"""
        k1 = merged(110, 100)
        k1.merged_count = 2
        k2 = merged(105, 98)
        k2.merged_count = 1
        result = merge_up(k1, k2)
        assert result.merged_count == 3


# ── merge_down 测试 ──


class TestMergeDown:
    def test_takes_lower_high_lower_low(self):
        """向下合并取较低的 high 和较低的 low"""
        k1 = merged(110, 100)
        k2 = merged(105, 98)
        result = merge_down(k1, k2)
        assert result.high == 105  # min(110, 105)
        assert result.low == 98    # min(100, 98)


# ── CKLineManager 测试 ──


class TestCKLineManager:
    def test_empty_sequence(self):
        """空序列"""
        mgr = CKLineManager()
        assert mgr.merged_klines == []
        assert mgr.direction is None
        assert mgr.raw_count == 0

    def test_single_kline(self):
        """单根K线直接追加"""
        mgr = CKLineManager()
        mgr.process_new_kline(kline(100, 90, ts=1000))
        assert len(mgr.merged_klines) == 1
        assert mgr.merged_klines[0].high == 100
        assert mgr.merged_klines[0].low == 90
        assert mgr.raw_count == 1

    def test_no_inclusion_appends(self):
        """非包含关系 → 追加新K线"""
        mgr = CKLineManager()
        mgr.process_new_kline(kline(100, 90, ts=1))  # 第一根
        mgr.process_new_kline(kline(110, 100, ts=2))  # 向上，无包含
        assert len(mgr.merged_klines) == 2
        assert mgr.direction == Direction.UP

    def test_inclusion_upward_merge(self):
        """上升趋势中包含 → 向上合并"""
        mgr = CKLineManager()
        mgr.process_new_kline(kline(100, 90, ts=1))   # 基准
        mgr.process_new_kline(kline(110, 100, ts=2))   # 向上 → Direction.UP
        mgr.process_new_kline(kline(108, 102, ts=3))   # 被包含 → 向上合并
        assert len(mgr.merged_klines) == 2
        # 向上合并: max(110,108)=110, max(100,102)=102
        assert mgr.merged_klines[-1].high == 110
        assert mgr.merged_klines[-1].low == 102

    def test_inclusion_downward_merge(self):
        """下降趋势中包含 → 向下合并"""
        mgr = CKLineManager()
        mgr.process_new_kline(kline(100, 90, ts=1))
        mgr.process_new_kline(kline(90, 80, ts=2))     # 向下 → Direction.DOWN
        mgr.process_new_kline(kline(88, 82, ts=3))      # 被包含 → 向下合并
        assert len(mgr.merged_klines) == 2
        # 向下合并: min(90,88)=88, min(80,82)=80
        assert mgr.merged_klines[-1].high == 88
        assert mgr.merged_klines[-1].low == 80

    def test_direction_preserved(self):
        """包含合并不改变方向"""
        mgr = CKLineManager()
        mgr.process_new_kline(kline(100, 90, ts=1))
        mgr.process_new_kline(kline(110, 100, ts=2))   # UP
        dir_before = mgr.direction
        mgr.process_new_kline(kline(108, 102, ts=3))   # 包含合并
        assert mgr.direction == dir_before

    def test_incremental_consistency(self):
        """增量处理与批量处理结果一致"""
        klines = [
            kline(100, 90, ts=i) for i in range(5)
        ]
        # 修改部分K线使序列有变化
        klines[1] = kline(110, 100, ts=1)
        klines[2] = kline(108, 102, ts=2)  # 包含
        klines[3] = kline(120, 112, ts=3)
        klines[4] = kline(115, 110, ts=4)  # 包含

        # 增量
        mgr1 = CKLineManager()
        for k in klines:
            mgr1.process_new_kline(k)

        # 批量
        mgr2 = CKLineManager()
        mgr2.process_batch(klines)

        assert len(mgr1.merged_klines) == len(mgr2.merged_klines)
        for a, b in zip(mgr1.merged_klines, mgr2.merged_klines):
            assert a.high == b.high
            assert a.low == b.low

    def test_reset(self):
        """重置后回到初始状态"""
        mgr = CKLineManager()
        mgr.process_new_kline(kline(100, 90))
        mgr.reset()
        assert mgr.merged_klines == []
        assert mgr.direction is None
        assert mgr.raw_count == 0

    def test_up_trend_direction(self):
        """连续上升 → 方向为 UP"""
        mgr = CKLineManager()
        mgr.process_new_kline(kline(100, 90, ts=1))
        mgr.process_new_kline(kline(110, 100, ts=2))
        assert mgr.direction == Direction.UP

    def test_down_trend_direction(self):
        """连续下降 → 方向为 DOWN"""
        mgr = CKLineManager()
        mgr.process_new_kline(kline(110, 100, ts=1))
        mgr.process_new_kline(kline(100, 90, ts=2))
        assert mgr.direction == Direction.DOWN

    def test_multi_merge_sequence(self):
        """多根连续包含合并"""
        mgr = CKLineManager()
        mgr.process_new_kline(kline(100, 90, ts=1))
        mgr.process_new_kline(kline(110, 100, ts=2))   # UP
        mgr.process_new_kline(kline(109, 101, ts=3))   # 包含 → 向上合并
        mgr.process_new_kline(kline(108, 102, ts=4))   # 包含 → 向上合并
        # 应该还是2根合并K线
        assert len(mgr.merged_klines) == 2
        # 最终: high=max(110,109,108)=110, low=max(100,101,102)=102
        last = mgr.merged_klines[-1]
        assert last.high == 110
        assert last.low == 102
