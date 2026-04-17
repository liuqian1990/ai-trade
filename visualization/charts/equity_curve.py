"""净值曲线图"""
import plotly.graph_objects as go

def create_equity_curve(equity: list[float]) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=equity, name="净值", line=dict(color="#26a69a")))
    fig.update_layout(title="净值曲线", yaxis_title="净值", xaxis_title="交易序号")
    return fig
