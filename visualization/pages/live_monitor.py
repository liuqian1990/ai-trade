"""实盘监控 — 实时模拟演示 - 专业交易终端风格"""
from __future__ import annotations

import random
from datetime import datetime
from typing import Any

import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from chan_engine.kline.raw_kline import CKLineUnit
from chan_engine.analyzer import CChanAnalyzer
from indicators.rsi import rsi
from indicators.ma import ema


def _generate_streaming_klines(n: int = 200, seed: int = 42) -> list[CKLineUnit]:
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


def _create_metric_card(label: str, value: str, change: str | None = None, accent: str = "blue") -> str:
    """创建指标卡片的HTML"""
    change_html = ""
    if change:
        change_class = "positive" if "+" in str(change) else "negative"
        if change == "N/A":
            change_class = ""
        change_html = f'<div class="metric-change {change_class}">{change}</div>'

    return f"""
    <div class="metric-card {accent}-accent">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        {change_html}
    </div>
    """


def _create_price_chart(closes: list[float], ema20: list[float] | None = None) -> go.Figure:
    """创建价格走势图"""
    fig = go.Figure()

    # 添加价格线
    fig.add_trace(go.Scatter(
        y=closes,
        mode='lines',
        name='Price',
        line=dict(color='#00d4aa', width=2),
        fill='tozeroy',
        fillcolor='rgba(0, 212, 170, 0.1)'
    ))

    # 添加EMA
    if ema20 and len(ema20) > 0:
        padding = [None] * (len(closes) - len(ema20))
        padded_ema = padding + ema20
        fig.add_trace(go.Scatter(
            y=padded_ema,
            mode='lines',
            name='EMA 20',
            line=dict(color='#1e90ff', width=2, dash='dot')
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
        height=350,
        hovermode='x unified',
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(color='#9ca3af')
        )
    )

    return fig


def _create_rsi_chart(rsi_vals: list[float]) -> go.Figure:
    """创建RSI图表"""
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        y=rsi_vals,
        mode='lines',
        name='RSI',
        line=dict(color='#f7b500', width=2)
    ))

    # 超买超卖线
    fig.add_hline(y=70, line_dash="dash", line_color="#ff4757",
                  annotation_text="Overbought", annotation_position="right",
                  annotation_font_color="#ff4757")
    fig.add_hline(y=30, line_dash="dash", line_color="#00d4aa",
                  annotation_text="Oversold", annotation_position="right",
                  annotation_font_color="#00d4aa")

    fig.update_layout(
        title=dict(
            text='<b>RSI (14)</b>',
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
            tickfont=dict(color='#9ca3af'),
            range=[0, 100]
        ),
        plot_bgcolor='#1a1d24',
        paper_bgcolor='#1a1d24',
        font=dict(color='#e0e3eb'),
        margin=dict(l=0, r=0, t=40, b=0),
        height=200,
        hovermode='x unified'
    )

    return fig


# 页面标题
st.markdown('<h2 style="color: #e0e3eb; margin-bottom: 1.5rem;">Live Market Monitor</h2>', unsafe_allow_html=True)

# 信息提示
st.markdown("""
<div style="padding: 1rem 1.5rem; background: linear-gradient(135deg, rgba(30, 144, 255, 0.1) 0%, rgba(0, 212, 170, 0.1) 100%);
            border-left: 4px solid #1e90ff; border-radius: 8px; margin-bottom: 1.5rem;">
    <div style="color: #e0e3eb; font-size: 0.875rem;">
        <span style="color: #1e90ff; font-weight: 700;">ℹ️ SIMULATION MODE</span>
        <span style="color: #9ca3af;"> — Currently displaying simulated data. Configure exchange API credentials to connect to live markets.</span>
    </div>
</div>
""", unsafe_allow_html=True)

# 侧边栏参数
with st.sidebar:
    st.markdown('<div style="padding: 1rem; background: linear-gradient(135deg, #1a1d24 0%, #252830 100%); border-radius: 12px; border: 1px solid #2a2e38; margin-bottom: 1rem;">', unsafe_allow_html=True)
    st.markdown('<h3 style="color: #e0e3eb; margin-bottom: 0.5rem;">⚙️ Monitor Settings</h3>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    n_bars = st.slider("K-lines Count", 50, 500, 200)
    auto_refresh = st.checkbox("Auto Refresh (5s)", value=False)

    # 添加刷新按钮
    if st.button("🔄 Refresh Now", use_container_width=True):
        st.rerun()

# 运行分析
klines = _generate_streaming_klines(n_bars)
analyzer = CChanAnalyzer()
analyzer.process_batch(klines)
closes = [k.close for k in klines]

# 实时价格
latest = closes[-1]
prev = closes[-2] if len(closes) > 1 else latest
change = (latest - prev) / prev * 100
high_price = max(closes)
low_price = min(closes)

# 顶部指标卡片
col1, col2, col3, col4 = st.columns(4)
with col1:
    change_color = "green" if change >= 0 else "red"
    change_display = f"{change:+.2f}%" if change != 0 else "0.00%"
    st.markdown(_create_metric_card("Latest Price", f"${latest:,.2f}", change_display, change_color), unsafe_allow_html=True)
with col2:
    st.markdown(_create_metric_card("24h High", f"${high_price:,.2f}", None, "blue"), unsafe_allow_html=True)
with col3:
    st.markdown(_create_metric_card("24h Low", f"${low_price:,.2f}", None, "blue"), unsafe_allow_html=True)
with col4:
    st.markdown(_create_metric_card("K-lines", len(closes), None, "purple"), unsafe_allow_html=True)

st.markdown("<hr>", unsafe_allow_html=True)

# 价格走势 + EMA
st.plotly_chart(_create_price_chart(closes, ema(closes, 20)), use_container_width=True)

st.markdown("<hr>", unsafe_allow_html=True)

# RSI
st.markdown('<h3 style="color: #e0e3eb; margin-bottom: 1rem;">Technical Indicators</h3>', unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    rsi_vals = rsi(closes, 14)
    if rsi_vals:
        st.plotly_chart(_create_rsi_chart(rsi_vals), use_container_width=True)

        # RSI 当前值
        current_rsi = rsi_vals[-1]
        rsi_status = "Neutral"
        rsi_color = "#9ca3af"
        if current_rsi > 70:
            rsi_status = "Overbought"
            rsi_color = "#ff4757"
        elif current_rsi < 30:
            rsi_status = "Oversold"
            rsi_color = "#00d4aa"

        st.markdown(f"""
        <div style="padding: 1rem; background: linear-gradient(135deg, #1a1d24 0%, #252830 100%);
                    border-radius: 12px; border-left: 3px solid {rsi_color}; text-align: center;">
            <div style="color: #9ca3af; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.05em; font-weight: 600;">RSI Status</div>
            <div style="color: {rsi_color}; font-size: 1.5rem; font-weight: 700; margin: 0.5rem 0;">{rsi_status}</div>
            <div style="color: #e0e3eb; font-size: 1rem;">{current_rsi:.2f}</div>
        </div>
        """, unsafe_allow_html=True)

with col2:
    # 缠论结构状态
    st.markdown('<h4 style="color: #9ca3af; margin-bottom: 0.5rem; font-size: 0.875rem; text-transform: uppercase; letter-spacing: 0.05em;">Chan Theory Structure</h4>', unsafe_allow_html=True)

    status_cards = [
        ("Merged K-lines", len(analyzer.merged_klines), "blue"),
        ("Fractals", len(analyzer.fractals), "purple"),
        ("Strokes", len(analyzer.strokes), "green"),
        ("Segments", len(analyzer.segments), "blue"),
        ("Pivots", len(analyzer.pivots), "yellow"),
        ("Buy/Sell Points", len(analyzer.bs_points), "red"),
    ]

    for label, value, accent in status_cards:
        st.markdown(f"""
        <div style="padding: 0.75rem 1rem; background: linear-gradient(135deg, #1a1d24 0%, #252830 100%);
                    border-radius: 8px; border-left: 3px solid var(--accent-{accent}); margin-bottom: 0.5rem;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div style="color: #9ca3af; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.05em; font-weight: 600;">{label}</div>
                <div style="color: #e0e3eb; font-size: 1.25rem; font-weight: 700;">{value}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<hr>", unsafe_allow_html=True)

# 最近的分型和买卖点
col1, col2 = st.columns(2)

with col1:
    st.markdown('<h4 style="color: #9ca3af; margin-bottom: 0.5rem; font-size: 0.875rem; text-transform: uppercase; letter-spacing: 0.05em;">Recent Fractals</h4>', unsafe_allow_html=True)

    if analyzer.fractals:
        recent = analyzer.fractals[-10:]
        frac_data = []
        for i, f in enumerate(reversed(recent), 1):
            f_type = f.fractal_type.value
            f_emoji = "🔴" if "top" in f_type.lower() else "🟢"
            f_display = f"{f_emoji} {f_type.upper()}"

            frac_data.append({
                "#": i,
                "Type": f_display,
                "Price": f"${f.price:.2f}",
                "K-line": f.kline_idx
            })
        st.dataframe(frac_data, use_container_width=True, hide_index=True)
    else:
        st.info("📊 No fractals detected yet")

with col2:
    st.markdown('<h4 style="color: #9ca3af; margin-bottom: 0.5rem; font-size: 0.875rem; text-transform: uppercase; letter-spacing: 0.05em;">Recent Buy/Sell Points</h4>', unsafe_allow_html=True)

    if analyzer.bs_points:
        recent = analyzer.bs_points[-10:]
        bsp_data = []
        for i, bp in enumerate(reversed(recent), 1):
            bsp_type = bp.bsp_type.value
            bsp_emoji = "🟢" if "buy" in bsp_type.lower() else "🔴"
            bsp_display = f"{bsp_emoji} {bsp_type.upper()}"

            bsp_data.append({
                "#": i,
                "Type": bsp_display,
                "Price": f"${bp.price:.2f}"
            })
        st.dataframe(bsp_data, use_container_width=True, hide_index=True)
    else:
        st.info("📊 No buy/sell points detected yet")

# 侧边栏信息
with st.sidebar:
    st.markdown('<div style="padding: 1rem; background: linear-gradient(135deg, #1a1d24 0%, #252830 100%); border-radius: 12px; border: 1px solid #2a2e38; margin-bottom: 1rem;">', unsafe_allow_html=True)
    st.markdown('<h3 style="color: #e0e3eb; margin-bottom: 0.5rem;">📊 Market Status</h3>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # 市场状态
    trend = "Sideways"
    trend_color = "#9ca3af"
    trend_emoji = "➡️"

    if len(closes) > 20:
        recent_trend = (closes[-1] - closes[-20]) / closes[-20]
        if recent_trend > 0.02:
            trend = "Uptrend"
            trend_color = "#00d4aa"
            trend_emoji = "📈"
        elif recent_trend < -0.02:
            trend = "Downtrend"
            trend_color = "#ff4757"
            trend_emoji = "📉"

    st.markdown(f"""
    <div style="padding: 1rem; background: linear-gradient(135deg, #1a1d24 0%, #252830 100%);
                border-radius: 12px; border-left: 3px solid {trend_color}; text-align: center; margin-bottom: 0.5rem;">
        <div style="font-size: 2rem; margin-bottom: 0.25rem;">{trend_emoji}</div>
        <div style="color: {trend_color}; font-size: 1.25rem; font-weight: 700;">{trend}</div>
    </div>
    """, unsafe_allow_html=True)

    # 波动率
    if len(closes) > 1:
        volatility = (sum(abs((closes[i] - closes[i-1]) / closes[i-1]) for i in range(1, len(closes))) / len(closes)) * 100
        vol_level = "Low" if volatility < 1 else "Medium" if volatility < 2 else "High"
        vol_color = "#00d4aa" if volatility < 1 else "#f7b500" if volatility < 2 else "#ff4757"

        st.markdown(f"""
        <div style="padding: 1rem; background: #1a1d24; border-radius: 12px; border-left: 3px solid {vol_color}; margin-bottom: 0.5rem;">
            <div style="color: #9ca3af; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.05em; font-weight: 600;">Volatility</div>
            <div style="color: {vol_color}; font-size: 1.25rem; font-weight: 700; margin: 0.25rem 0;">{vol_level}</div>
            <div style="color: #9ca3af; font-size: 0.875rem;">{volatility:.2f}% avg change</div>
        </div>
        """, unsafe_allow_html=True)

    # 添加时间戳和自动刷新倒计时
    if auto_refresh:
        st.markdown(f"""
        <div style="padding: 0.75rem; background: rgba(0, 212, 170, 0.1); border-radius: 8px; border: 1px solid #00d4aa; text-align: center; margin-top: 1rem;">
            <div style="color: #00d4aa; font-size: 0.75rem; font-weight: 600;">⏱️ AUTO-REFRESH ENABLED</div>
            <div style="color: #9ca3af; font-size: 0.75rem; margin-top: 0.25rem;">Updates every 5 seconds</div>
        </div>
        """, unsafe_allow_html=True)

        # JavaScript 自动刷新
        st.markdown("""
        <script>
        setTimeout(function() {
            location.reload();
        }, 5000);
        </script>
        """, unsafe_allow_html=True)

    st.markdown(f'<p style="color: #9ca3af; font-size: 0.75rem; text-align: center; margin-top: 1rem;">Last updated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>', unsafe_allow_html=True)

# 页面底部提示
st.markdown("""
<div style="padding: 1rem 1.5rem; background: linear-gradient(135deg, rgba(247, 181, 0, 0.1) 0%, rgba(255, 71, 87, 0.1) 100%);
            border-left: 4px solid #f7b500; border-radius: 8px; margin-top: 1.5rem;">
    <div style="color: #e0e3eb; font-size: 0.875rem;">
        <span style="color: #f7b500; font-weight: 700;">⚠️ DISCLAIMER</span>
        <span style="color: #9ca3af;"> — This is a simulation environment using historical data patterns. Connect to live exchanges for real-time trading signals. Past performance does not guarantee future results.</span>
    </div>
</div>
""", unsafe_allow_html=True)
