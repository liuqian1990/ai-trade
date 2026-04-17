"""风险分析 — 风控指标展示 - 专业交易终端风格"""
from __future__ import annotations

import random
from datetime import datetime

import streamlit as st
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from chan_engine.kline.raw_kline import CKLineUnit
from backtest.engine import CBacktestEngine
from backtest.stats.performance import CPerformanceCalculator


def _generate_klines(n: int = 500, seed: int = 42) -> list[CKLineUnit]:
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
def _compute_risk(n_bars: int = 500, seed: int = 42):
    klines = _generate_klines(n_bars, seed)
    closes = [k.close for k in klines]
    returns = np.diff(closes) / closes[:-1]

    capital = 100000.0
    engine = CBacktestEngine(initial_capital=capital)
    result = engine.run(klines)

    # 计算净值收益率序列
    eq_curve = result.get("equity_curve", [capital])
    if eq_curve and len(eq_curve) > 1:
        eq_returns = []
        for i in range(1, len(eq_curve)):
            prev = eq_curve[i - 1]
            cur = eq_curve[i]
            eq_returns.append((cur - prev) / prev if prev > 0 else 0.0)
    else:
        eq_returns = []

    trades = result.get("trades", [])
    stats = {
        "sharpe_ratio": CPerformanceCalculator.sharpe_ratio(eq_returns),
        "sortino_ratio": CPerformanceCalculator.sortino_ratio(eq_returns),
        "max_drawdown": CPerformanceCalculator.max_drawdown(eq_curve) * 100,
        "win_rate": CPerformanceCalculator.win_rate(trades) * 100,
        "profit_factor": CPerformanceCalculator.profit_factor(trades),
        "total_trades": result.get("total_trades", 0),
    }

    return closes, returns, result, stats, eq_curve


def _create_metric_card(label: str, value: str, subtitle: str | None = None, accent: str = "blue") -> str:
    """创建指标卡片的HTML"""
    subtitle_html = ""
    if subtitle:
        subtitle_html = f'<div style="color: #9ca3af; font-size: 0.75rem; margin-top: 0.25rem;">{subtitle}</div>'

    return f"""
    <div class="metric-card {accent}-accent">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        {subtitle_html}
    </div>
    """


def _create_returns_distribution_chart(returns: list[float]) -> go.Figure:
    """创建收益率分布图"""
    ret_pct = [float(r) * 100 for r in returns]

    # 颜色映射
    colors = ['#00d4aa' if r >= 0 else '#ff4757' for r in ret_pct]

    fig = go.Figure(data=[
        go.Bar(
            y=ret_pct,
            marker_color=colors,
            name='Return %'
        )
    ])

    fig.update_layout(
        title=dict(
            text='<b>Returns Distribution</b>',
            font=dict(size=18, color='#e0e3eb')
        ),
        xaxis=dict(
            showgrid=False,
            zeroline=False,
            showticklabels=False,
        ),
        yaxis=dict(
            title='Return (%)',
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


def _create_price_chart(closes: list[float]) -> go.Figure:
    """创建价格序列图"""
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        y=closes,
        mode='lines',
        name='Price',
        line=dict(color='#1e90ff', width=2),
        fill='tozeroy',
        fillcolor='rgba(30, 144, 255, 0.1)'
    ))

    fig.update_layout(
        title=dict(
            text='<b>Price Series</b>',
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


def _create_drawdown_chart(equity_curve: list[float]) -> go.Figure:
    """创建回撤图"""
    if not equity_curve or len(equity_curve) < 2:
        fig = go.Figure()
        fig.update_layout(height=300)
        return fig

    # 计算回撤
    peak = equity_curve[0]
    drawdowns = []
    for value in equity_curve:
        if value > peak:
            peak = value
        drawdown = (peak - value) / peak * 100
        drawdowns.append(drawdown)

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        y=drawdowns,
        mode='lines',
        name='Drawdown',
        fill='tozeroy',
        line=dict(color='#ff4757', width=2),
        fillcolor='rgba(255, 71, 87, 0.2)'
    ))

    fig.update_layout(
        title=dict(
            text='<b>Drawdown Analysis</b>',
            font=dict(size=18, color='#e0e3eb')
        ),
        xaxis=dict(
            showgrid=False,
            zeroline=False,
            showticklabels=False,
        ),
        yaxis=dict(
            title='Drawdown (%)',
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


# 页面标题
st.markdown('<h2 style="color: #e0e3eb; margin-bottom: 1.5rem;">Risk Analysis</h2>', unsafe_allow_html=True)

closes, returns, result, stats, eq_curve = _compute_risk()

# 风控指标卡片 - 第一行
col1, col2, col3, col4 = st.columns(4)
with col1:
    dd_color = "red" if stats.get('max_drawdown', 0) > 20 else "yellow"
    st.markdown(_create_metric_card("Max Drawdown", f"{stats.get('max_drawdown', 0):.2f}%", "Peak to Trough", dd_color), unsafe_allow_html=True)
with col2:
    wr_color = "green" if stats.get('win_rate', 0) >= 50 else "red"
    st.markdown(_create_metric_card("Win Rate", f"{stats.get('win_rate', 0):.1f}%", "Trading Accuracy", wr_color), unsafe_allow_html=True)
with col3:
    pf_color = "green" if stats.get('profit_factor', 0) > 1.5 else "yellow" if stats.get('profit_factor', 0) > 1 else "red"
    st.markdown(_create_metric_card("Profit Factor", f"{stats.get('profit_factor', 0):.2f}", "Gross Profit/Loss", pf_color), unsafe_allow_html=True)
with col4:
    st.markdown(_create_metric_card("Total Trades", stats.get("total_trades", 0), "Sample Size", "blue"), unsafe_allow_html=True)

# 风控指标卡片 - 第二行
col1, col2, col3 = st.columns(3)
with col1:
    sr_color = "green" if stats.get('sharpe_ratio', 0) > 1 else "yellow" if stats.get('sharpe_ratio', 0) > 0 else "red"
    st.markdown(_create_metric_card("Sharpe Ratio", f"{stats.get('sharpe_ratio', 0):.2f}", "Risk-Adjusted Return", sr_color), unsafe_allow_html=True)
with col2:
    sortino_color = "green" if stats.get('sortino_ratio', 0) > 1 else "yellow" if stats.get('sortino_ratio', 0) > 0 else "red"
    st.markdown(_create_metric_card("Sortino Ratio", f"{stats.get('sortino_ratio', 0):.2f}", "Downside Risk", sortino_color), unsafe_allow_html=True)
with col3:
    st.markdown(_create_metric_card("Initial Capital", f"${result.get('initial_capital', 0):,.0f}", None, "blue"), unsafe_allow_html=True)

st.markdown("<hr>", unsafe_allow_html=True)

# 图表区域
col1, col2 = st.columns(2)

with col1:
    if len(returns) > 0:
        st.plotly_chart(_create_returns_distribution_chart(returns), use_container_width=True)
    else:
        st.info("📊 Insufficient data for returns distribution")

with col2:
    if len(closes) > 0:
        st.plotly_chart(_create_price_chart(closes), use_container_width=True)
    else:
        st.info("📊 No price data available")

st.markdown("<hr>", unsafe_allow_html=True)

# 回撤分析
if eq_curve and len(eq_curve) > 1:
    st.plotly_chart(_create_drawdown_chart(eq_curve), use_container_width=True)
    st.markdown("<hr>", unsafe_allow_html=True)

# 详细统计表格
st.markdown('<h3 style="color: #e0e3eb; margin-bottom: 1rem;">Detailed Statistics</h3>', unsafe_allow_html=True)

# 创建统计卡片
stat_cards = [
    ("Sharpe Ratio", f"{stats.get('sharpe_ratio', 0):.3f}", "blue", "Measures risk-adjusted returns"),
    ("Sortino Ratio", f"{stats.get('sortino_ratio', 0):.3f}", "blue", "Focuses on downside risk"),
    ("Max Drawdown", f"{stats.get('max_drawdown', 0):.2f}%", "red", "Maximum peak-to-trough decline"),
    ("Win Rate", f"{stats.get('win_rate', 0):.1f}%", "green", "Percentage of profitable trades"),
    ("Profit Factor", f"{stats.get('profit_factor', 0):.2f}", "yellow", "Ratio of gross profit to gross loss"),
    ("Total Trades", str(stats.get('total_trades', 0)), "purple", "Total number of trades executed"),
    ("Initial Capital", f"${result.get('initial_capital', 0):,.0f}", "blue", "Starting capital amount"),
    ("Final Equity", f"${result.get('final_equity', 0):,.0f}", "green", "Ending capital amount"),
]

# 分两列显示
col1, col2 = st.columns(2)

with col1:
    for i, (label, value, accent, tooltip) in enumerate(stat_cards[:4]):
        st.markdown(f"""
        <div style="padding: 1rem; background: linear-gradient(135deg, #1a1d24 0%, #252830 100%); border-radius: 12px; border-left: 3px solid var(--accent-{accent}); margin-bottom: 0.5rem;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <div style="color: #9ca3af; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.05em; font-weight: 600;">{label}</div>
                    <div style="color: #e0e3eb; font-size: 1.5rem; font-weight: 700; margin: 0.25rem 0;">{value}</div>
                    <div style="color: #9ca3af; font-size: 0.75rem;">{tooltip}</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

with col2:
    for i, (label, value, accent, tooltip) in enumerate(stat_cards[4:]):
        st.markdown(f"""
        <div style="padding: 1rem; background: linear-gradient(135deg, #1a1d24 0%, #252830 100%); border-radius: 12px; border-left: 3px solid var(--accent-{accent}); margin-bottom: 0.5rem;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <div style="color: #9ca3af; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.05em; font-weight: 600;">{label}</div>
                    <div style="color: #e0e3eb; font-size: 1.5rem; font-weight: 700; margin: 0.25rem 0;">{value}</div>
                    <div style="color: #9ca3af; font-size: 0.75rem;">{tooltip}</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

# 风险评估
st.markdown("<hr>", unsafe_allow_html=True)
st.markdown('<h3 style="color: #e0e3eb; margin-bottom: 1rem;">Risk Assessment</h3>', unsafe_allow_html=True)

# 风险等级评估
max_dd = stats.get('max_drawdown', 0)
sharpe = stats.get('sharpe_ratio', 0)
win_rate = stats.get('win_rate', 0)

risk_score = 0
risk_factors = []

if max_dd < 10:
    risk_score += 3
elif max_dd < 20:
    risk_score += 2
elif max_dd < 30:
    risk_score += 1

if sharpe > 2:
    risk_score += 3
elif sharpe > 1:
    risk_score += 2
elif sharpe > 0:
    risk_score += 1

if win_rate > 60:
    risk_score += 2
elif win_rate > 50:
    risk_score += 1

# 风险等级
if risk_score >= 7:
    risk_level = "Low Risk"
    risk_color = "#00d4aa"
    risk_emoji = "🟢"
elif risk_score >= 4:
    risk_level = "Medium Risk"
    risk_color = "#f7b500"
    risk_emoji = "🟡"
else:
    risk_level = "High Risk"
    risk_color = "#ff4757"
    risk_emoji = "🔴"

st.markdown(f"""
<div style="padding: 2rem; background: linear-gradient(135deg, #1a1d24 0%, #252830 100%); border-radius: 12px; border: 2px solid {risk_color}; text-align: center;">
    <div style="font-size: 3rem; margin-bottom: 1rem;">{risk_emoji}</div>
    <div style="color: {risk_color}; font-size: 2rem; font-weight: 800; margin-bottom: 0.5rem;">{risk_level}</div>
    <div style="color: #9ca3af; font-size: 1rem;">Risk Score: {risk_score}/8</div>
</div>
""", unsafe_allow_html=True)

# 侧边栏
with st.sidebar:
    st.markdown('<div style="padding: 1rem; background: linear-gradient(135deg, #1a1d24 0%, #252830 100%); border-radius: 12px; border: 1px solid #2a2e38; margin-bottom: 1rem;">', unsafe_allow_html=True)
    st.markdown('<h3 style="color: #e0e3eb; margin-bottom: 0.5rem;">📊 Risk Metrics</h3>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # 风险指标解释
    explanations = [
        ("Sharpe Ratio", "Measures return per unit of risk. >2 is excellent, 1-2 is good, <1 is poor."),
        ("Sortino Ratio", "Similar to Sharpe but only penalizes downside volatility."),
        ("Max Drawdown", "Largest peak-to-trough decline. Lower is better."),
        ("Win Rate", "Percentage of trades that are profitable."),
        ("Profit Factor", "Ratio of total profits to total losses. >1.5 is good."),
    ]

    for title, desc in explanations:
        with st.expander(title):
            st.markdown(f'<p style="color: #9ca3af; font-size: 0.875rem; line-height: 1.5;">{desc}</p>', unsafe_allow_html=True)

    # 添加时间戳
    st.markdown(f'<p style="color: #9ca3af; font-size: 0.75rem; text-align: center; margin-top: 1rem;">Last updated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>', unsafe_allow_html=True)
