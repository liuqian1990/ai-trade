"""回撤图"""
import plotly.graph_objects as go

def create_drawdown_chart(equity: list[float]) -> go.Figure:
    peak = equity[0] if equity else 0
    drawdowns = []
    for eq in equity:
        peak = max(peak, eq)
        dd = (peak - eq) / peak if peak > 0 else 0
        drawdowns.append(-dd * 100)
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=drawdowns, fill="tozeroy", name="回撤%"))
    fig.update_layout(title="回撤图", yaxis_title="回撤 (%)")
    return fig
