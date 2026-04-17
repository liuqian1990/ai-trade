"""Streamlit 仪表板主入口 - 专业交易终端风格"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st

# 自定义CSS - 专业交易终端风格
CUSTOM_CSS = """
<style>
    /* 全局样式 */
    :root {
        --bg-primary: #0e1117;
        --bg-secondary: #1a1d24;
        --bg-tertiary: #252830;
        --text-primary: #e0e3eb;
        --text-secondary: #9ca3af;
        --accent-green: #00d4aa;
        --accent-red: #ff4757;
        --accent-blue: #1e90ff;
        --accent-yellow: #f7b500;
        --accent-purple: #9b59b6;
        --border-color: #2a2e38;
    }

    .stApp {
        background: linear-gradient(180deg, var(--bg-primary) 0%, #131719 100%);
    }

    /* 标题样式 */
    .main-title {
        font-size: 2.5rem;
        font-weight: 800;
        background: linear-gradient(135deg, var(--accent-green) 0%, var(--accent-blue) 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 0.5rem;
        letter-spacing: -0.02em;
    }

    .main-subtitle {
        font-size: 1rem;
        color: var(--text-secondary);
        font-weight: 400;
        margin-bottom: 2rem;
        letter-spacing: 0.02em;
    }

    /* 导航栏样式 */
    .stNavigation {
        background: var(--bg-secondary);
        border-radius: 12px;
        padding: 0.5rem;
        border: 1px solid var(--border-color);
    }

    /* 侧边栏样式 */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, var(--bg-secondary) 0%, var(--bg-primary) 100%);
        border-right: 1px solid var(--border-color);
    }

    [data-testid="stSidebar"] > div:first-child {
        background: none;
    }

    /* 指标卡片样式 */
    .metric-card {
        background: linear-gradient(135deg, var(--bg-secondary) 0%, var(--bg-tertiary) 100%);
        border: 1px solid var(--border-color);
        border-radius: 12px;
        padding: 1.25rem;
        margin: 0.5rem 0;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
        transition: all 0.3s ease;
    }

    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(0, 212, 170, 0.15);
        border-color: var(--accent-green);
    }

    .metric-card.green-accent {
        border-left: 3px solid var(--accent-green);
    }

    .metric-card.red-accent {
        border-left: 3px solid var(--accent-red);
    }

    .metric-card.blue-accent {
        border-left: 3px solid var(--accent-blue);
    }

    .metric-label {
        font-size: 0.75rem;
        color: var(--text-secondary);
        text-transform: uppercase;
        letter-spacing: 0.05em;
        font-weight: 600;
    }

    .metric-value {
        font-size: 1.75rem;
        font-weight: 700;
        color: var(--text-primary);
        margin: 0.5rem 0;
    }

    .metric-change {
        font-size: 0.875rem;
        font-weight: 600;
    }

    .metric-change.positive {
        color: var(--accent-green);
    }

    .metric-change.negative {
        color: var(--accent-red);
    }

    /* Plotly 图表容器 */
    .plotly-chart {
        background: var(--bg-secondary);
        border-radius: 12px;
        border: 1px solid var(--border-color);
    }

    /* 数据表格样式 */
    .dataframe {
        background: var(--bg-secondary);
        border-radius: 12px;
        border: 1px solid var(--border-color);
        overflow: hidden;
    }

    .dataframe thead th {
        background: var(--bg-tertiary);
        color: var(--text-primary);
        font-weight: 600;
        text-transform: uppercase;
        font-size: 0.75rem;
        letter-spacing: 0.05em;
        padding: 1rem;
    }

    .dataframe tbody td {
        padding: 0.75rem 1rem;
        border-bottom: 1px solid var(--border-color);
        color: var(--text-primary);
    }

    .dataframe tbody tr:hover {
        background: var(--bg-tertiary);
    }

    /* Tab 样式 */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
        background: var(--bg-secondary);
        padding: 0.5rem;
        border-radius: 12px;
        border: 1px solid var(--border-color);
    }

    .stTabs [data-baseweb="tab"] {
        background: transparent;
        border-radius: 8px;
        padding: 0.75rem 1.5rem;
        color: var(--text-secondary);
        font-weight: 600;
        transition: all 0.2s ease;
    }

    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, var(--accent-blue) 0%, var(--accent-green) 100%);
        color: white;
    }

    /* 分隔线样式 */
    hr {
        border-color: var(--border-color);
        margin: 2rem 0;
    }

    /* 按钮样式 */
    .stButton > button {
        background: linear-gradient(135deg, var(--accent-blue) 0%, var(--accent-green) 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1.5rem;
        font-weight: 600;
        transition: all 0.2s ease;
    }

    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(30, 144, 255, 0.3);
    }

    /* 输入框样式 */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input {
        background: var(--bg-tertiary);
        border: 1px solid var(--border-color);
        color: var(--text-primary);
        border-radius: 8px;
    }

    /* 滑块样式 */
    .stSlider > div > div > div {
        background: var(--bg-tertiary);
    }

    /* Info/Warning/Success 框样式 */
    .stAlert {
        background: var(--bg-secondary);
        border: 1px solid var(--border-color);
        border-radius: 12px;
        padding: 1rem 1.5rem;
    }

    /* 代码块样式 */
    .stCode {
        background: var(--bg-tertiary);
        border: 1px solid var(--border-color);
        border-radius: 12px;
        padding: 1rem;
    }
</style>
"""

# 应用全局样式
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# 页面配置
st.set_page_config(
    page_title="Chan Theory Trading Terminal",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义标题区域
st.markdown("""
<div style="padding: 1rem 0;">
    <h1 class="main-title">CHAN THEORY</h1>
    <p class="main-subtitle">Cryptocurrency Automated Trading Terminal</p>
</div>
""", unsafe_allow_html=True)

# 创建导航
pg = st.navigation([
    st.Page("pages/overview.py", title="Overview"),
    st.Page("pages/trade_analysis.py", title="Trade Analysis"),
    st.Page("pages/risk_analysis.py", title="Risk Analysis"),
    st.Page("pages/live_monitor.py", title="Live Monitor"),
])

pg.run()
