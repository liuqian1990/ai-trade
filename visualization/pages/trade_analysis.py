"""交易分析 — 回测结果展示 - 专业交易终端风格"""
from __future__ import annotations

import random
from datetime import datetime
from typing import Any

import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from chan_engine.kline.raw_kline import CKLineUnit
from chan_engine.analyzer import CChanAnalyzer
from backtest.engine import CBacktestEngine
from backtest.report import CBacktestReport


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
def _run_backtest(n_bars: int = 500, seed: int = 42, capital: float = 100000):
    klines = _generate_klines(n_bars, seed)
    engine = CBacktestEngine(initial_capital=capital)
    result = engine.run(klines)
    return result


def _create_metric_card(label: str, value: str, change: str | None = None, accent: str = "blue") -> str:
    """创建指标卡片的HTML"""
    change_html = ""
    if change:
        change_class = "positive" if "+" in str(change) or change.replace("%", "").replace("+", "").replace("-", "").strip().replace(".", "").isdigit() and float(change.replace("%", "")) > 0 else "negative"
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


def _create_equity_curve(equity_curve: list[float]) -> go.Figure:
    """创建净值曲线图"""
    fig = go.Figure()

    # 计算收益百分比
    if equity_curve and len(equity_curve) > 1:
        initial = equity_curve[0]
        returns = [(v - initial) / initial * 100 for v in equity_curve]

        fig.add_trace(go.Scatter(
            y=returns,
            mode='lines',
            name='Return %',
            line=dict(color='#00d4aa', width=2),
            fill='tozeroy',
            fillcolor='rgba(0, 212, 170, 0.1)'
        ))

        fig.update_layout(
            title=dict(
                text='<b>Equity Curve</b>',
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
            height=350,
            hovermode='x unified'
        )
    else:
        fig.update_layout(
            title=dict(text='<b>Equity Curve</b>', font=dict(size=18, color='#e0e3eb')),
            height=350
        )

    return fig


# 页面标题
st.markdown('<h2 style="color: #e0e3eb; margin-bottom: 1.5rem;">Backtest Analysis</h2>', unsafe_allow_html=True)

# 侧边栏参数
with st.sidebar:
    st.markdown('<div style="padding: 1rem; background: linear-gradient(135deg, #1a1d24 0%, #252830 100%); border-radius: 12px; border: 1px solid #2a2e38; margin-bottom: 1rem;">', unsafe_allow_html=True)
    st.markdown('<h3 style="color: #e0e3eb; margin-bottom: 0.5rem;">⚙️ Parameters</h3>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    n_bars = st.slider("K-lines Count", 100, 1000, 500, 100)
    capital = st.number_input("Initial Capital (USDT)", value=100000.0, step=10000.0, min_value=10000.0)

result = _run_backtest(n_bars=n_bars, capital=capital)

# 计算收益率
total_return_pct = (result['total_pnl'] / result['initial_capital'] * 100) if result['initial_capital'] > 0 else 0

# 顶部指标卡片
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(_create_metric_card("Initial Capital", f"${result['initial_capital']:,.0f}", None, "blue"), unsafe_allow_html=True)
with col2:
    st.markdown(_create_metric_card("Final Equity", f"${result['final_equity']:,.0f}", f"{total_return_pct:+.2f}%", "green" if total_return_pct >= 0 else "red"), unsafe_allow_html=True)
with col3:
    st.markdown(_create_metric_card("Total P&L", f"${result['total_pnl']:,.2f}", f"{total_return_pct:+.2f}%", "green" if total_return_pct >= 0 else "red"), unsafe_allow_html=True)
with col4:
    st.markdown(_create_metric_card("Total Trades", result['total_trades'], None, "purple"), unsafe_allow_html=True)

st.markdown("<hr>", unsafe_allow_html=True)

# 净值曲线
if result["equity_curve"] and len(result["equity_curve"]) > 1:
    st.plotly_chart(_create_equity_curve(result["equity_curve"]), use_container_width=True)
else:
    st.info("📊 No equity curve data available. Increase the number of K-lines to generate trading signals.")

st.markdown("<hr>", unsafe_allow_html=True)

# 交易列表
st.markdown('<h3 style="color: #e0e3eb; margin-bottom: 1rem;">Trade History</h3>', unsafe_allow_html=True)

if result["trades"]:
    trade_data = []
    for i, t in enumerate(result["trades"][-50:], 1):  # 只显示最近50个
        side = t.get("side", "-")
        entry_price = t.get('entry_price', 0)
        exit_price = t.get('exit_price', 0)
        pnl = t.get('pnl', 0)

        # 格式化交易方向
        side_emoji = "🟢" if "buy" in str(side).lower() else "🔴"
        side_display = f"{side_emoji} {str(side).upper()}"

        # 计算收益率
        return_pct = (pnl / entry_price * 100) if entry_price > 0 else 0

        trade_data.append({
            "#": i,
            "Side": side_display,
            "Entry": f"${entry_price:.2f}",
            "Exit": f"${exit_price:.2f}",
            "P&L": f"${pnl:.2f}",
            "Return": f"{return_pct:+.2f}%"
        })

    st.dataframe(trade_data, use_container_width=True, hide_index=True)
else:
    st.warning(f"""
    ⚠️ **No trades generated** — The simulated data may not meet the strategy trigger conditions.

    **Suggestions:**
    - Increase the number of K-lines (current: {n_bars})
    - Try different random seeds
    - Connect to real market data for live trading signals

    The backtest engine is functioning correctly but requires appropriate market conditions to generate trades.
    """)

st.markdown("<hr>", unsafe_allow_html=True)

# 完整报告
st.markdown('<h3 style="color: #e0e3eb; margin-bottom: 1rem;">Full Report</h3>', unsafe_allow_html=True)

report_text = CBacktestReport.generate(result)

# 美化代码块显示
st.markdown(f"""
<div style="background: #1a1d24; border: 1px solid #2a2e38; border-radius: 12px; padding: 1.5rem; font-family: 'Courier New', monospace; font-size: 0.875rem; color: #e0e3eb; line-height: 1.6; white-space: pre-wrap;">
{report_text}
</div>
""", unsafe_allow_html=True)

# 侧边栏统计
with st.sidebar:
    st.markdown('<div style="padding: 1rem; background: #1a1d24; border-radius: 12px; border: 1px solid #2a2e38; margin-bottom: 1rem;">', unsafe_allow_html=True)
    st.markdown('<h4 style="color: #e0e3eb; margin-bottom: 0.5rem;">📊 Statistics</h4>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # 计算额外统计
    trades = result.get("trades", [])
    if trades:
        winning_trades = [t for t in trades if t.get("pnl", 0) > 0]
        losing_trades = [t for t in trades if t.get("pnl", 0) < 0]

        st.markdown('<div style="padding: 1rem; background: #1a1d24; border-radius: 12px; border-left: 3px solid #00d4aa; margin-bottom: 0.5rem;">', unsafe_allow_html=True)
        st.markdown(f'<p style="color: #9ca3af; font-size: 0.875rem; margin: 0;">Winning Trades</p>', unsafe_allow_html=True)
        st.markdown(f'<p style="color: #00d4aa; font-size: 1.25rem; font-weight: 700; margin: 0.25rem 0;">{len(winning_trades)}</p>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div style="padding: 1rem; background: #1a1d24; border-radius: 12px; border-left: 3px solid #ff4757; margin-bottom: 0.5rem;">', unsafe_allow_html=True)
        st.markdown(f'<p style="color: #9ca3af; font-size: 0.875rem; margin: 0;">Losing Trades</p>', unsafe_allow_html=True)
        st.markdown(f'<p style="color: #ff4757; font-size: 1.25rem; font-weight: 700; margin: 0.25rem 0;">{len(losing_trades)}</p>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        win_rate = len(winning_trades) / len(trades) * 100 if trades else 0
        st.markdown('<div style="padding: 1rem; background: #1a1d24; border-radius: 12px; border-left: 3px solid #1e90ff;">', unsafe_allow_html=True)
        st.markdown(f'<p style="color: #9ca3af; font-size: 0.875rem; margin: 0;">Win Rate</p>', unsafe_allow_html=True)
        st.markdown(f'<p style="color: #1e90ff; font-size: 1.25rem; font-weight: 700; margin: 0.25rem 0;">{win_rate:.1f}%</p>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # 添加时间戳
    st.markdown(f'<p style="color: #9ca3af; font-size: 0.75rem; text-align: center; margin-top: 1rem;">Last updated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>', unsafe_allow_html=True)
