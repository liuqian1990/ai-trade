"""缠论K线图 — 生成完整的缠论分析图表"""

from __future__ import annotations

import plotly.graph_objects as go
from plotly.graph_objects import Figure

from chan_engine.analyzer import CChanAnalyzer, CChanResult
from chan_engine.kline.raw_kline import CKLineUnit
from visualization.chart_layers import (
    add_bsp_layer,
    add_fractal_layer,
    add_kline_layer,
    add_pivot_layer,
    add_segment_layer,
    add_stroke_layer,
)


def create_chan_chart(
    klines: list[CKLineUnit],
    result: CChanResult | None = None,
    analyzer: CChanAnalyzer | None = None,
    title: str = "缠论分析",
) -> Figure:
    """生成缠论分析图表

    Args:
        klines: 原始K线列表
        result: 分析结果 (与analyzer二选一)
        analyzer: 分析器实例 (与result二选一)
        title: 图表标题

    Returns:
        plotly Figure 对象
    """
    if result is None and analyzer is not None:
        result = analyzer._snapshot()

    fig = go.Figure()

    # 基础K线
    timestamps = [k.timestamp for k in klines]
    opens = [k.open for k in klines]
    highs = [k.high for k in klines]
    lows = [k.low for k in klines]
    closes = [k.close for k in klines]

    add_kline_layer(fig, opens, highs, lows, closes, timestamps)

    if result:
        add_fractal_layer(fig, result.fractals, timestamps)
        add_stroke_layer(fig, result.strokes, timestamps)
        add_segment_layer(fig, result.segments, timestamps)
        add_pivot_layer(fig, result.pivots, timestamps)
        add_bsp_layer(fig, result.bs_points, timestamps)

    fig.update_layout(
        title=title,
        yaxis_title="价格",
        xaxis_title="时间",
        template="plotly_dark",
        height=800,
        xaxis_rangeslider_visible=False,
    )

    return fig
