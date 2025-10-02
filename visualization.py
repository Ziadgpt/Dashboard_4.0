import pandas as pd
import numpy as np
import plotly.graph_objs as go
import plotly.express as px

# ---------- Equity Curve ----------
def equity_curve(df: pd.DataFrame):
    if "equity" not in df.columns:
        return go.Figure()
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df["datetime"], y=df["equity"], mode="lines", line=dict(color="#00ff99", width=2)))
    fig.update_layout(template="plotly_dark", title="Equity Curve")
    return fig

# ---------- Drawdown Curve ----------
def drawdown(df: pd.DataFrame):
    if "equity" not in df.columns:
        return go.Figure()
    df = df.copy()
    df["cummax"] = df["equity"].cummax()
    df["drawdown"] = df["equity"]/df["cummax"] - 1
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df["datetime"], y=df["drawdown"], mode="lines", line=dict(color="#ff4d4d", width=2)))
    fig.update_layout(template="plotly_dark", title="Drawdown Curve", yaxis=dict(tickformat=".0%"))
    return fig

# ---------- Monthly Heatmap ----------
def monthly_heatmap(monthly_df: pd.DataFrame):
    if monthly_df.empty:
        return go.Figure()
    months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    monthly_df = monthly_df.reindex(columns=months, fill_value=0)
    fig = px.imshow(monthly_df.values, labels=dict(x="Month", y="Year", color="Return"),
                    x=monthly_df.columns, y=monthly_df.index, color_continuous_scale="RdYlGn",
                    aspect="auto", text_auto=".1%")
    fig.update_layout(template="plotly_dark", title="Monthly Returns Heatmap")
    return fig

# ---------- Rolling Performance ----------
def rolling_performance(df: pd.DataFrame, window: int = 30):
    if "returns" not in df.columns:
        return go.Figure(), go.Figure()
    df = df.copy()
    ann = np.sqrt(252)
    df["roll_vol"] = df["returns"].rolling(window).std() * ann
    df["roll_sharpe"] = (df["returns"].rolling(window).mean()*252) / df["roll_vol"]

    fig_vol = go.Figure()
    fig_vol.add_trace(go.Scatter(x=df["datetime"], y=df["roll_vol"], mode="lines", line=dict(color="#ffaa00", width=2)))
    fig_vol.update_layout(template="plotly_dark", title=f"Rolling Volatility ({window}d)", yaxis=dict(tickformat=".0%"))

    fig_sharpe = go.Figure()
    fig_sharpe.add_trace(go.Scatter(x=df["datetime"], y=df["roll_sharpe"], mode="lines", line=dict(color="#00ccff", width=2)))
    fig_sharpe.update_layout(template="plotly_dark", title=f"Rolling Sharpe Ratio ({window}d)")

    return fig_vol, fig_sharpe

# ---------- PnL Distribution ----------
def pnl_distribution(bt: pd.DataFrame):
    if "pnl" not in bt.columns:
        return go.Figure()
    fig = go.Figure()
    fig.add_trace(go.Histogram(x=bt["pnl"], nbinsx=30, marker_color="#00ccff", opacity=0.8))
    fig.update_layout(template="plotly_dark", title="Distribution of Trade PnL")
    return fig

# ---------- Exposure Timeline ----------
def exposure_timeline(bt: pd.DataFrame):
    if "pos" not in bt.columns:
        return go.Figure()
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=bt["datetime"], y=bt["pos"].astype(float), mode="lines", line=dict(color="#ffaa00", width=2)))
    fig.update_layout(template="plotly_dark", title="Exposure Timeline")
    return fig
