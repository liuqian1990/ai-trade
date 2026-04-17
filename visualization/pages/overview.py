"""总览面板 — 展示缠论分析概览 - 专业交易终端风格"""
from __future__ import annotations

import random
from datetime import datetime

import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from chan_engine.kline.raw_kline import CKLineUnit
from chan_engine.analyzer import CChanAnalyzer
from indicators.ma import ema
from indicators.rsi import rsi
from indicators.macd import macd as calc_macd


def _generate_klines(n: int = 300, seed: int = 42) -> list[CKLineUnit]:
    random.seed(seed)
    klines: list[CKLineUnit] = []
    price = 50000.0
    for i in range(n):
        o = price
        h = price + random.uniform(100, 500)
        low = price - random.uniform(100, 500)
        c = price + random.uniform(-300, 300)
        klines.append(CKLineUnit(
            timestamp=i * 3600000, open=o, high=h, low=low, close=c,
            volume=random.uniform(10, 100),
        ))
        price = c
    return klines


@st.cache_data(ttl=60)
def _run_analysis(n_bars: int = 300, seed: int = 42):
    klines = _generate_klines(n_bars, seed)
    analyzer = CChanAnalyzer()
    analyzer.process_batch(klines)
    closes = [k.close for k in klines]
    highs = [k.high for k in klines]
    lows = [k.low for k in klines]
    volumes = [k.volume for k in klines]
    return analyzer, closes, highs, lows, volumes, klines


def _create_metric_card(label: str, value: str | float, change: str | None = None, accent: str = "blue") -> str:
    """创建指标卡片的HTML"""
    change_html = ""
    if change:
        change_class = "positive" if "+" in str(change) else "negative"
        change_html = f'<div class="metric-change {change_class}">{change}</div>'

    return f"""
    <div class="metric-card {accent}-accent">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        {change_html}
    </div>
    """


def _create_price_chart(closes: list[float], highs: list[float], lows: list[float]) -> go.Figure:
    """创建价格走势图"""
    fig = go.Figure()

    # 添加K线图样式
    fig.add_trace(go.Scatter(
        y=closes,
        mode='lines',
        name='Price',
        line=dict(color='#00d4aa', width=2),
        fill='tozeroy',
        fillcolor='rgba(0, 212, 170, 0.1)'
    ))

    fig.update_layout(
        title=dict(
            text='<b>Price Movement</b>',
            font=dict(size=18, color='#e0e3eb')
        ),
        xaxis=dict(
            showgrid=False,
            zeroline=False,
            showticklabels=False,
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor='#2a2e38',
            zeroline=False,
            tickfont=dict(color='#9ca3af')
        ),
        plot_bgcolor='#1a1d24',
        paper_bgcolor='#1a1d24',
        font=dict(color='#e0e3eb'),
        margin=dict(l=0, r=0, t=40, b=0),
        height=300,
        hovermode='x unified'
    )

    return fig


def _create_indicator_chart(values: list[float], name: str, color: str = "#1e90ff") -> go.Figure:
    """创建技术指标图"""
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        y=values,
        mode='lines',
        name=name,
        line=dict(color=color, width=2)
    ))

    fig.update_layout(
        title=dict(
            text=f'<b>{name}</b>',
            font=dict(size=16, color='#e0e3eb')
        ),
        xaxis=dict(
            showgrid=False,
            zeroline=False,
            showticklabels=False,
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor='#2a2e38',
            zeroline=False,
            tickfont=dict(color='#9ca3af')
        ),
        plot_bgcolor='#1a1d24',
        paper_bgcolor='#1a1d24',
        font=dict(color='#e0e3eb'),
        margin=dict(l=0, r=0, t=40, b=0),
        height=250,
        hovermode='x unified'
    )

    return fig


# 页面标题
st.markdown('<h2 style="color: #e0e3eb; margin-bottom: 1.5rem;">Market Overview</h2>', unsafe_allow_html=True)

analyzer, closes, highs, lows, volumes, klines = _run_analysis()

# 计算指标
n_merged = len(analyzer.merged_klines)
n_fractals = len(analyzer.fractals)
n_strokes = len(analyzer.strokes)
n_segments = len(analyzer.segments)
n_pivots = len(analyzer.pivots)
n_bsp = len(analyzer.bs_points)

# 价格变化
price_change = ((closes[-1] - closes[0]) / closes[0] * 100) if len(closes) > 1 else 0

# 顶部指标卡片
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(_create_metric_card("Latest Price", f"${closes[-1]:,.2f}", f"{price_change:+.2f}%", "green"), unsafe_allow_html=True)
with col2:
    st.markdown(_create_metric_card("24h Volume", f"{sum(volumes):,.0f}", None, "blue"), unsafe_allow_html=True)
with col3:
    st.markdown(_create_metric_card("Merged Klines", n_merged, None, "blue"), unsafe_allow_html=True)
with col4:
    st.markdown(_create_metric_card("Fractals", n_fractals, None, "purple"), unsafe_allow_html=True)

# 第二行指标
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(_create_metric_card("Strokes", n_strokes, None, "blue"), unsafe_allow_html=True)
with col2:
    st.markdown(_create_metric_card("Segments", n_segments, None, "blue"), unsafe_allow_html=True)
with col3:
    st.markdown(_create_metric_card("Pivots", n_pivots, None, "yellow"), unsafe_allow_html=True)
with col4:
    st.markdown(_create_metric_card("Buy/Sell Points", n_bsp, None, "green"), unsafe_allow_html=True)

st.markdown("<hr>", unsafe_allow_html=True)

# 价格走势图
st.plotly_chart(_create_price_chart(closes, highs, lows), use_container_width=True)

st.markdown("<hr>", unsafe_allow_html=True)

# 技术指标
st.markdown('<h3 style="color: #e0e3eb; margin-bottom: 1rem;">Technical Indicators</h3>', unsafe_allow_html=True)

tab_ema, tab_rsi, tab_macd = st.tabs(["EMA", "RSI", "MACD"])

with tab_ema:
    ema20 = ema(closes, 20)
    if ema20:
        st.plotly_chart(_create_indicator_chart(ema20, "EMA 20", "#00d4aa"), use_container_width=True)

with tab_rsi:
    rsi_vals = rsi(closes, 14)
    if rsi_vals:
        # RSI 图表带超买超卖线
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            y=rsi_vals,
            mode='lines',
            name='RSI',
            line=dict(color='#f7b500', width=2)
        ))
        fig.add_hline(y=70, line_dash="dash", line_color="#ff4757", annotation_text="Overbought")
        fig.add_hline(y=30, line_dash="dash", line_color="#00d4aa", annotation_text="Oversold")
        fig.update_layout(
            title=dict(text='<b>RSI (14)</b>', font=dict(size=16, color='#e0e3eb')),
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=True, gridcolor='#2a2e38', zeroline=False, tickfont=dict(color='#9ca3af')),
            plot_bgcolor='#1a1d24',
            paper_bgcolor='#1a1d24',
            font=dict(color='#e0e3eb'),
            margin=dict(l=0, r=0, t=40, b=0),
            height=250,
            hovermode='x unified'
        )
        st.plotly_chart(fig, use_container_width=True)

with tab_macd:
    dif, dea, hist = calc_macd(closes)
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=dif, mode='lines', name='DIF', line=dict(color='#1e90ff', width=2)))
    fig.add_trace(go.Scatter(y=dea, mode='lines', name='DEA', line=dict(color='#ff4757', width=2)))
    fig.add_trace(go.Bar(y=hist, name='Histogram', marker_color=['#00d4aa' if v >= 0 else '#ff4757' for v in hist]))
    fig.update_layout(
        title=dict(text='<b>MACD</b>', font=dict(size=16, color='#e0e3eb')),
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=True, gridcolor='#2a2e38', zeroline=False, tickfont=dict(color='#9ca3af')),
        plot_bgcolor='#1a1d24',
        paper_bgcolor='#1a1d24',
        font=dict(color='#e0e3eb'),
        margin=dict(l=0, r=0, t=40, b=0),
        height=250,
        hovermode='x unified',
        barmode='overlay'
    )
    st.plotly_chart(fig, use_container_width=True)

st.markdown("<hr>", unsafe_allow_html=True)

# 缠论结构
st.markdown('<h3 style="color: #e0e3eb; margin-bottom: 1rem;">Chan Theory Structure</h3>', unsafe_allow_html=True)

if n_strokes > 0:
    st.markdown('<h4 style="color: #9ca3af; margin-bottom: 0.5rem;">Stroke List</h4>', unsafe_allow_html=True)
    struct_data = []
    for i, s in enumerate(analyzer.strokes[-20:]):  # 只显示最近20个
        struct_data.append({
            "Stroke #": i + 1,
            "Direction": "↑ UP" if s.direction.value == "up" else "↓ DOWN",
            "Start Price": f"${s.start_price:.2f}",
            "End Price": f"${s.end_price:.2f}",
            "Change": f"{((s.end_price - s.start_price) / s.start_price * 100):+.2f}%"
        })
    st.dataframe(struct_data, use_container_width=True, hide_index=True)
else:
    st.info("📊 No stroke structures formed yet. Try increasing the number of K-lines.")

if n_pivots > 0:
    st.markdown('<h4 style="color: #9ca3af; margin-bottom: 0.5rem;">Pivot List</h4>', unsafe_allow_html=True)
    pivot_data = []
    for i, p in enumerate(analyzer.pivots):
        pivot_data.append({
            "Pivot #": i + 1,
            "ZG": f"${p.zg:.2f}",
            "ZD": f"${p.zd:.2f}",
            "GG": f"${p.gg:.2f}",
            "DD": f"${p.dd:.2f}",
        })
    st.dataframe(pivot_data, use_container_width=True, hide_index=True)

if n_bsp > 0:
    st.markdown('<h4 style="color: #9ca3af; margin-bottom: 0.5rem;">Buy/Sell Points</h4>', unsafe_allow_html=True)
    bsp_data = []
    for bp in analyzer.bs_points[-20:]:  # 只显示最近20个
        bsp_type = bp.bsp_type.value
        color_emoji = "🟢" if "buy" in bsp_type.lower() else "🔴"
        bsp_data.append({
            "Type": f"{color_emoji} {bsp_type}",
            "Price": f"${bp.price:.2f}",
        })
    st.dataframe(bsp_data, use_container_width=True, hide_index=True)

# 侧边栏信息
with st.sidebar:
    st.markdown('<div style="padding: 1rem; background: linear-gradient(135deg, #1a1d24 0%, #252830 100%); border-radius: 12px; border: 1px solid #2a2e38; margin-bottom: 1rem;">', unsafe_allow_html=True)
    st.markdown('<h3 style="color: #e0e3eb; margin-bottom: 0.5rem;">⚙️ Control Panel</h3>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div style="padding: 1rem; background: #1a1d24; border-radius: 12px; border-left: 3px solid #00d4aa; margin-bottom: 0.5rem;">', unsafe_allow_html=True)
    st.markdown(f'<p style="color: #9ca3af; font-size: 0.875rem; margin: 0;">Simulated Data</p>', unsafe_allow_html=True)
    st.markdown(f'<p style="color: #e0e3eb; font-size: 1.25rem; font-weight: 700; margin: 0.25rem 0;">{len(closes)} K-lines</p>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div style="padding: 1rem; background: #1a1d24; border-radius: 12px; border-left: 3px solid #1e90ff; margin-bottom: 0.5rem;">', unsafe_allow_html=True)
    st.markdown(f'<p style="color: #9ca3af; font-size: 0.875rem; margin: 0;">Merged K-lines</p>', unsafe_allow_html=True)
    st.markdown(f'<p style="color: #e0e3eb; font-size: 1.25rem; font-weight: 700; margin: 0.25rem 0;">{n_merged}</p>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div style="padding: 1rem; background: #1a1d24; border-radius: 12px; border-left: 3px solid #9b59b6; margin-bottom: 0.5rem;">', unsafe_allow_html=True)
    st.markdown(f'<p style="color: #9ca3af; font-size: 0.875rem; margin: 0;">Fractals</p>', unsafe_allow_html=True)
    st.markdown(f'<p style="color: #e0e3eb; font-size: 1.25rem; font-weight: 700; margin: 0.25rem 0;">{n_fractals}</p>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div style="padding: 1rem; background: #1a1d24; border-radius: 12px; border-left: 3px solid #00d4aa; margin-bottom: 0.5rem;">', unsafe_allow_html=True)
    st.markdown(f'<p style="color: #9ca3af; font-size: 0.875rem; margin: 0;">Strokes</p>', unsafe_allow_html=True)
    st.markdown(f'<p style="color: #e0e3eb; font-size: 1.25rem; font-weight: 700; margin: 0.25rem 0;">{n_strokes}</p>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div style="padding: 1rem; background: #1a1d24; border-radius: 12px; border-left: 3px solid #f7b500; margin-bottom: 0.5rem;">', unsafe_allow_html=True)
    st.markdown(f'<p style="color: #9ca3af; font-size: 0.875rem; margin: 0;">Pivots</p>', unsafe_allow_html=True)
    st.markdown(f'<p style="color: #e0e3eb; font-size: 1.25rem; font-weight: 700; margin: 0.25rem 0;">{n_pivots}</p>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div style="padding: 1rem; background: #1a1d24; border-radius: 12px; border-left: 3px solid #ff4757;">', unsafe_allow_html=True)
    st.markdown(f'<p style="color: #9ca3af; font-size: 0.875rem; margin: 0;">Buy/Sell Points</p>', unsafe_allow_html=True)
    st.markdown(f'<p style="color: #e0e3eb; font-size: 1.25rem; font-weight: 700; margin: 0.25rem 0;">{n_bsp}</p>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # 添加时间戳
    st.markdown(f'<p style="color: #9ca3af; font-size: 0.75rem; text-align: center; margin-top: 1rem;">Last updated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>', unsafe_allow_html=True)
