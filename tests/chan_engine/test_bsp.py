"""买卖点检测测试"""

import pytest

from chan_engine.bsp.bs_point import CBSPoint
from chan_engine.enums import BSPointType


class TestCBSPoint:
    def test_buy_types(self):
        """买点类型判断"""
        for btype in [BSPointType.FIRST_BUY, BSPointType.SECOND_BUY, BSPointType.THIRD_BUY]:
            p = CBSPoint(bsp_type=btype, price=100.0)
            assert p.is_buy is True
            assert p.is_sell is False

    def test_sell_types(self):
        """卖点类型判断"""
        for stype in [BSPointType.FIRST_SELL, BSPointType.SECOND_SELL, BSPointType.THIRD_SELL]:
            p = CBSPoint(bsp_type=stype, price=100.0)
            assert p.is_sell is True
            assert p.is_buy is False

    def test_bsp_type_enum(self):
        """买卖点枚举值"""
        assert BSPointType.FIRST_BUY.value == "1b"
        assert BSPointType.THIRD_SELL.value == "3s"
        assert BSPointType.FIRST_BUY.is_buy is True
        assert BSPointType.FIRST_SELL.is_sell is True
