"""买卖点列表 — 编排所有6个detector"""

from __future__ import annotations

from chan_engine.bsp.bs_point import CBSPoint
from chan_engine.divergence.divergence import CDivergence
from chan_engine.enums import BSPointType, TrendType
from chan_engine.fractal.fractal import CFractal
from chan_engine.pivot.pivot import CPivot
from chan_engine.stroke.stroke import CStroke
from chan_engine.trend.trend_type import CTrend


class CBSPointList:
    """买卖点检测器 — 整合所有6类买卖点检测

    顺序:
    1. 先检测一买/一卖 (需要趋势+背驰)
    2. 再检测二买/二卖 (需要前一买/一卖)
    3. 最后检测三买/三卖 (需要中枢)
    """

    def __init__(self) -> None:
        self._points: list[CBSPoint] = []

    @property
    def points(self) -> list[CBSPoint]:
        return self._points

    def detect(
        self,
        trend: CTrend | None,
        pivots: list[CPivot],
        divergences: list[CDivergence],
        strokes: list[CStroke],
        fractals: list[CFractal],
    ) -> list[CBSPoint]:
        """检测所有买卖点"""
        self._points.clear()

        # 一买/一卖: 趋势末尾 + 背驰
        self._detect_first_bs(trend, divergences, fractals)

        # 二买/二卖: 基于一买/一卖的回调
        self._detect_second_bs(strokes, fractals)

        # 三买/三卖: 基于中枢突破/跌破
        self._detect_third_bs(pivots, strokes, fractals)

        return self._points

    def _detect_first_bs(
        self,
        trend: CTrend | None,
        divergences: list[CDivergence],
        fractals: list[CFractal],
    ) -> None:
        """一买: 下跌趋势+底背驰; 一卖: 上涨趋势+顶背驰"""
        for div in divergences:
            if trend is None:
                continue

            if div.is_bottom_divergence and trend.is_downtrend:
                # 找最近的底分型
                bottom_fractals = [f for f in fractals if f.is_bottom]
                if bottom_fractals:
                    last_bottom = bottom_fractals[-1]
                    self._points.append(CBSPoint(
                        bsp_type=BSPointType.FIRST_BUY,
                        price=last_bottom.price,
                        fractal=last_bottom,
                        divergence=div,
                        index=len(self._points),
                    ))

            elif div.is_top_divergence and trend.is_uptrend:
                top_fractals = [f for f in fractals if f.is_top]
                if top_fractals:
                    last_top = top_fractals[-1]
                    self._points.append(CBSPoint(
                        bsp_type=BSPointType.FIRST_SELL,
                        price=last_top.price,
                        fractal=last_top,
                        divergence=div,
                        index=len(self._points),
                    ))

    def _detect_second_bs(
        self,
        strokes: list[CStroke],
        fractals: list[CFractal],
    ) -> None:
        """二买: 一买后回调低点>=一买低点; 二卖: 一卖后反弹高点<=一卖高点"""
        first_buys = [p for p in self._points if p.bsp_type == BSPointType.FIRST_BUY]
        first_sells = [p for p in self._points if p.bsp_type == BSPointType.FIRST_SELL]

        for fb in first_buys:
            # 找一买之后的底分型（必须在一买之后的位置）
            fb_idx = fb.fractal.kline_idx if fb.fractal else -1
            for f in fractals:
                if f.is_bottom and f.kline_idx > fb_idx and f.price >= fb.price:
                    self._points.append(CBSPoint(
                        bsp_type=BSPointType.SECOND_BUY,
                        price=f.price,
                        fractal=f,
                        index=len(self._points),
                    ))
                    break

        for fs in first_sells:
            fs_idx = fs.fractal.kline_idx if fs.fractal else -1
            for f in fractals:
                if f.is_top and f.kline_idx > fs_idx and f.price <= fs.price:
                    self._points.append(CBSPoint(
                        bsp_type=BSPointType.SECOND_SELL,
                        price=f.price,
                        fractal=f,
                        index=len(self._points),
                    ))
                    break

    def _detect_third_bs(
        self,
        pivots: list[CPivot],
        strokes: list[CStroke],
        fractals: list[CFractal],
    ) -> None:
        """三买: 突破中枢后回调，回调低点>ZG; 三卖: 跌破中枢后反弹，反弹高点<ZD"""
        for pivot in pivots:
            if not pivot.is_valid or not pivot.is_confirmed:
                continue

            # 三买: 向上脱离中枢后回调
            for stroke in strokes:
                if pivot.is_exited_up(stroke):
                    # 找脱离中枢之后的底分型
                    for f in fractals:
                        if f.is_bottom and f.kline_idx > stroke.index and f.price > pivot.zg:
                            self._points.append(CBSPoint(
                                bsp_type=BSPointType.THIRD_BUY,
                                price=f.price,
                                fractal=f,
                                pivot=pivot,
                                index=len(self._points),
                            ))
                            break
                    break

            # 三卖: 向下脱离中枢后反弹
            for stroke in strokes:
                if pivot.is_exited_down(stroke):
                    for f in fractals:
                        if f.is_top and f.kline_idx > stroke.index and f.price < pivot.zd:
                            self._points.append(CBSPoint(
                                bsp_type=BSPointType.THIRD_SELL,
                                price=f.price,
                                fractal=f,
                                pivot=pivot,
                                index=len(self._points),
                            ))
                            break
                    break
