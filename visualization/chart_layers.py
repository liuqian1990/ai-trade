"""缠论图表图层 — 模块化图层系统

每个函数接受 plotly figure 并叠加对应图层。
"""

from __future__ import annotations

import plotly.graph_objects as go
from plotly.graph_objects import Figure

from chan_engine.bsp.bs_point import CBSPoint
from chan_engine.enums import BSPointType, FractalType
from chan_engine.fractal.fractal import CFractal
from chan_engine.pivot.pivot import CPivot
from chan_engine.segment.segment import CSegment
from chan_engine.stroke.stroke import CStroke


def add_kline_layer(
    fig: Figure,
    opens: list[float],
    highs: list[float],
    lows: list[float],
    closes: list[float],
    timestamps: list | None = None,
    name: str = "K线",
) -> None:
    """添加K线图层 (蜡烛图)"""
    fig.add_trace(go.Candlestick(
        x=timestamps or list(range(len(opens))),
        open=opens, high=highs, low=lows, close=closes,
        name=name,
        increasing_line_color="#26a69a",
        decreasing_line_color="#ef5350",
    ))


def add_fractal_layer(
    fig: Figure,
    fractals: list[CFractal],
    timestamps: list | None = None,
) -> None:
    """添加分型标记图层"""
    top_x, top_y = [], []
    bot_x, bot_y = [], []

    for f in fractals:
        x = timestamps[f.kline_idx] if timestamps and f.kline_idx < len(timestamps) else f.kline_idx
        if f.is_top:
            top_x.append(x)
            top_y.append(f.price)
        else:
            bot_x.append(x)
            bot_y.append(f.price)

    if top_x:
        fig.add_trace(go.Scatter(
            x=top_x, y=top_y,
            mode="markers", name="顶分型",
            marker=dict(symbol="triangle-down", size=10, color="#ef5350"),
        ))
    if bot_x:
        fig.add_trace(go.Scatter(
            x=bot_x, y=bot_y,
            mode="markers", name="底分型",
            marker=dict(symbol="triangle-up", size=10, color="#26a69a"),
        ))


def add_stroke_layer(
    fig: Figure,
    strokes: list[CStroke],
    timestamps: list | None = None,
    merged_klines: list | None = None,
) -> None:
    """添加笔线图层"""
    if not strokes:
        return

    for i, s in enumerate(strokes):
        x_start = s.start.kline_idx if hasattr(s.start, "kline_idx") else 0
        x_end = s.end.kline_idx if hasattr(s.end, "kline_idx") else 0
        if timestamps and x_start < len(timestamps) and x_end < len(timestamps):
            x_start = timestamps[x_start]
            x_end = timestamps[x_end]

        color = "#2196F3" if s.is_up else "#FF9800"
        fig.add_trace(go.Scatter(
            x=[x_start, x_end],
            y=[s.start_price, s.end_price],
            mode="lines",
            line=dict(color=color, width=2),
            showlegend=(i == 0),
            name="向上笔" if s.is_up else "向下笔",
        ))


def add_segment_layer(
    fig: Figure,
    segments: list[CSegment],
    timestamps: list | None = None,
) -> None:
    """添加线段图层"""
    if not segments:
        return

    for seg in segments:
        x_start = seg.start.start.kline_idx if hasattr(seg.start.start, "kline_idx") else 0
        x_end = seg.end.end.kline_idx if hasattr(seg.end.end, "kline_idx") else 0
        if timestamps and x_start < len(timestamps) and x_end < len(timestamps):
            x_start = timestamps[x_start]
            x_end = timestamps[x_end]

        color = "#1565C0" if seg.is_up else "#E65100"
        fig.add_trace(go.Scatter(
            x=[x_start, x_end],
            y=[seg.start_price, seg.end_price],
            mode="lines",
            line=dict(color=color, width=3, dash="dash"),
            showlegend=(seg.index == 0),
            name="线段(上)" if seg.is_up else "线段(下)",
        ))


def add_pivot_layer(
    fig: Figure,
    pivots: list[CPivot],
    timestamps: list | None = None,
) -> None:
    """添加中枢矩形图层"""
    for p in pivots:
        start_idx = p.start_stroke.start.kline_idx if hasattr(p.start_stroke.start, "kline_idx") else 0
        end_idx = p.end_stroke.end.kline_idx if hasattr(p.end_stroke.end, "kline_idx") else 0

        if timestamps and start_idx < len(timestamps) and end_idx < len(timestamps):
            start_idx = timestamps[start_idx]
            end_idx = timestamps[end_idx]

        fig.add_shape(
            type="rect",
            x0=start_idx, x1=end_idx,
            y0=p.zd, y1=p.zg,
            fillcolor="rgba(255, 235, 59, 0.2)",
            line=dict(color="#FFC107", width=1),
        )


def add_bsp_layer(
    fig: Figure,
    bs_points: list[CBSPoint],
    timestamps: list | None = None,
) -> None:
    """添加买卖点标记图层"""
    buy_x, buy_y, buy_text = [], [], []
    sell_x, sell_y, sell_text = [], [], []

    for p in bs_points:
        x = p.fractal.kline_idx if p.fractal and hasattr(p.fractal, "kline_idx") else 0
        if timestamps and x < len(timestamps):
            x = timestamps[x]

        if p.is_buy:
            buy_x.append(x)
            buy_y.append(p.price)
            buy_text.append(p.bsp_type.value)
        else:
            sell_x.append(x)
            sell_y.append(p.price)
            sell_text.append(p.bsp_type.value)

    if buy_x:
        fig.add_trace(go.Scatter(
            x=buy_x, y=buy_y,
            mode="markers+text",
            text=buy_text, textposition="bottom center",
            name="买点",
            marker=dict(symbol="diamond", size=12, color="#4CAF50"),
        ))
    if sell_x:
        fig.add_trace(go.Scatter(
            x=sell_x, y=sell_y,
            mode="markers+text",
            text=sell_text, textposition="top center",
            name="卖点",
            marker=dict(symbol="diamond", size=12, color="#F44336"),
        ))
