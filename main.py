import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objs as go
import json, os

from parser import parse_backtest_excel
from metrics import compute_kpis, compute_monthly_returns
from visualization import equity_curve, drawdown, monthly_heatmap, rolling_performance, pnl_distribution, exposure_timeline

# -------------------- CONFIG --------------------
st.set_page_config(
    page_title="Trading Strategy Dashboard",
    page_icon="📊",
    layout="wide"
)

st.sidebar.title("📊 Dashboard Navigation")
page = st.sidebar.radio("Go to:", [
    "Executive Summary",
    "Performance & Risk",
    "Trades & Exposure",
    "Stress & Monte Carlo",
    "AI Insights",
    "📖 Preview Report Layout"
])

# -------------------- UPLOAD FILES --------------------
uploaded_files = st.sidebar.file_uploader(
    "Upload one or more backtest Excel files",
    type=["xlsx"], accept_multiple_files=True
)

strategies_data = {}
kpis_all = {}

for file in uploaded_files:
    df = parse_backtest_excel(file)
    if not df.empty:
        strategies_data[file.name] = df
        kpis_all[file.name] = compute_kpis(df)
    else:
        st.warning(f"⚠ {file.name}: could not extract equity/returns.")

if not strategies_data:
    st.info("📂 Upload one or more Excel backtests to begin.")
    st.stop()

# -------------------- KPI CARD --------------------
def kpi_card(label, value, positive=True):
    color = "#00ff99" if positive else "#ff4d4d"
    st.markdown(
        f"""
        <div style='background-color:#1a1a1a; padding:15px; border-radius:10px; 
                    text-align:center; border:1px solid {color};'>
            <h4 style='color:#f2f2f2; margin-bottom:5px;'>{label}</h4>
            <h2 style='color:{color}; margin:0;'>{value}</h2>
        </div>
        """, unsafe_allow_html=True
    )

# -------------------- PAGES --------------------
if page == "Executive Summary":
    st.title("📑 Executive Summary")

    # Show KPIs for first file
    first_key = list(strategies_data.keys())[0]
    kpis = kpis_all[first_key]

    cols = st.columns(4)
    kpi_card("CAGR", f"{kpis['CAGR']:.2%}", positive=(kpis["CAGR"] > 0))
    kpi_card("Sharpe", f"{kpis['Sharpe']:.2f}", positive=(kpis["Sharpe"] > 1))
    kpi_card("MaxDD", f"{kpis['Max Drawdown']:.2%}", positive=(kpis["Max Drawdown"] > -0.25))
    kpi_card("Volatility", f"{kpis['Volatility']:.2%}", positive=(kpis["Volatility"] < 0.20))

    st.markdown("---")
    st.subheader("📊 Strategy Comparison")

    comp = pd.DataFrame(kpis_all).T.round(4)
    st.dataframe(comp.style.format({
        "CAGR": "{:.2%}",
        "Sharpe": "{:.2f}",
        "Max Drawdown": "{:.2%}",
        "Volatility": "{:.2%}"
    }))

elif page == "Performance & Risk":
    st.title("📊 Performance & Risk")

    # Multi-strategy equity curves
    fig_eq = go.Figure()
    for name, df in strategies_data.items():
        fig_eq.add_trace(go.Scatter(
            x=df["datetime"], y=df["equity"],
            mode="lines", name=name
        ))
    fig_eq.update_layout(template="plotly_dark", title="Equity Curves")
    st.plotly_chart(fig_eq, use_container_width=True, key="multi_equity")

    # Multi-strategy drawdowns
    fig_dd = go.Figure()
    for name, df in strategies_data.items():
        dd = df["equity"] / df["equity"].cummax() - 1
        fig_dd.add_trace(go.Scatter(
            x=df["datetime"], y=dd,
            mode="lines", name=name
        ))
    fig_dd.update_layout(template="plotly_dark", title="Drawdown Comparison", yaxis=dict(tickformat=".0%"))
    st.plotly_chart(fig_dd, use_container_width=True, key="multi_drawdown")

    # Rolling performance for first strategy
    first_key = list(strategies_data.keys())[0]
    vol_fig, sharpe_fig = rolling_performance(strategies_data[first_key])
    st.plotly_chart(vol_fig, use_container_width=True, key="roll_vol")
    st.plotly_chart(sharpe_fig, use_container_width=True, key="roll_sharpe")

elif page == "Trades & Exposure":
    st.title("💹 Trades & Exposure")
    first_key = list(strategies_data.keys())[0]
    st.plotly_chart(pnl_distribution(strategies_data[first_key]), use_container_width=True, key="pnl_hist")
    st.plotly_chart(exposure_timeline(strategies_data[first_key]), use_container_width=True, key="exposure")

elif page == "Stress & Monte Carlo":
    st.title("⚡ Stress Tests & Monte Carlo Simulation")

    # -------- Stress Test Comparison --------
    st.subheader("📉 Stress Test (-20% Equity Shock)")

    fig_stress = go.Figure()
    for name, bt in strategies_data.items():
        shocked = bt.copy()
        shocked["equity_stress"] = shocked["equity"] * 0.8
        fig_stress.add_trace(go.Scatter(x=bt["datetime"], y=bt["equity"], name=f"{name} - Base"))
        fig_stress.add_trace(go.Scatter(x=shocked["datetime"], y=shocked["equity_stress"],
                                        name=f"{name} - Stress", line=dict(dash="dot")))
    fig_stress.update_layout(template="plotly_dark", title="Stress Test (-20% Shock)")
    st.plotly_chart(fig_stress, use_container_width=True, key="stress_multi")

    # -------- Monte Carlo Comparison --------
    st.subheader("🎲 Monte Carlo Simulation (Compare Strategies)")

    n_sims = st.slider("Number of Simulations", 100, 2000, 500, step=100)
    horizon = st.slider("Simulation Horizon (days)", 50, 365, 252, step=10)

    # Simulation results summary
    summary_rows = []
    combined_distributions = {}

    for name, bt in strategies_data.items():
        mu, sigma = bt["returns"].mean(), bt["returns"].std()
        sims = []
        for _ in range(n_sims):
            sim_r = np.random.normal(mu, sigma, horizon)
            sims.append((1 + pd.Series(sim_r)).cumprod())
        sims = pd.DataFrame(sims).T

        # Store final values for combined histogram
        combined_distributions[name] = sims.iloc[-1]

        # Plot 5 sample paths per strategy
        fig_mc = go.Figure()
        for i in range(min(5, sims.shape[1])):
            fig_mc.add_trace(go.Scatter(
                y=sims.iloc[:, i], mode="lines",
                line=dict(width=1), opacity=0.5, showlegend=False
            ))
        fig_mc.update_layout(template="plotly_dark",
                             title=f"Monte Carlo Simulation - {name}")
        st.plotly_chart(fig_mc, use_container_width=True, key=f"mc_{name}")

        # Compute stats
        final_vals = sims.iloc[-1]
        summary_rows.append({
            "Strategy": name,
            "Mean Final": final_vals.mean(),
            "Median Final": final_vals.median(),
            "Worst 5%": np.percentile(final_vals, 5),
            "Best 95%": np.percentile(final_vals, 95),
            "Prob Loss %": (final_vals < 1).mean() * 100
        })

    # Show summary comparison
    summary_df = pd.DataFrame(summary_rows)
    st.subheader("📊 Monte Carlo Results Summary")
    st.dataframe(summary_df.style.format({
        "Mean Final": "{:.2f}x",
        "Median Final": "{:.2f}x",
        "Worst 5%": "{:.2f}x",
        "Best 95%": "{:.2f}x",
        "Prob Loss %": "{:.2f}%"
    }))

    # -------- Combined Distribution Histogram --------
    st.subheader("📊 Combined Final Equity Distributions")

    fig_dist = go.Figure()
    for name, vals in combined_distributions.items():
        fig_dist.add_trace(go.Histogram(
            x=vals, name=name, opacity=0.5, nbinsx=50
        ))

    fig_dist.update_layout(
        barmode="overlay",
        template="plotly_dark",
        title="Final Equity Distribution (Monte Carlo, All Strategies)",
        xaxis=dict(title="Final Equity (x starting capital)"),
        yaxis=dict(title="Frequency")
    )
    st.plotly_chart(fig_dist, use_container_width=True, key="mc_combined")

elif page == "AI Insights":
    st.title("🧠 AI Insights")
    st.info("AI Analyst module integration placeholder.")

elif page == "📖 Preview Report Layout":
    st.title("📖 Preview Report Layout")
    st.write("This page will let you reorder sections before PDF export (to be integrated).")
