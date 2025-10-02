from __future__ import annotations
import io
import numpy as np
import pandas as pd
import yfinance as yf
import plotly.express as px
import plotly.graph_objs as go
import plotly.figure_factory as ff
import plotly.io as pio
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer, Image
from visualization import equity_curve, drawdown, monthly_heatmap

# ---------- Excel Export ----------
def to_excel(dfs: dict[str, pd.DataFrame]) -> bytes:
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        for name, df in dfs.items():
            df = df if isinstance(df, pd.DataFrame) else pd.DataFrame(df)
            df.to_excel(writer, sheet_name=name[:31], index=False)
            ws = writer.sheets[name[:31]]
            ws.freeze_panes(1, 0)
            fmt = writer.book.add_format({"num_format": "0.00"})
            for i, _ in enumerate(df.columns):
                ws.set_column(i, i, 15, fmt)
    return output.getvalue()

# ---------- Yahoo Finance Benchmark ----------
def get_benchmark(symbol: str, start=None, end=None) -> pd.DataFrame:
    data = yf.download(symbol, start=start, end=end, progress=False)
    if data.empty:
        return pd.DataFrame(columns=["datetime", "Adj Close", "returns"])
    data["returns"] = data["Adj Close"].pct_change().fillna(0.0)
    return data[["Adj Close","returns"]].reset_index().rename(columns={"Date":"datetime"})

# ---------- Monte Carlo ----------
def monte_carlo_simulation(returns: pd.Series,
                           n_sims: int = 500,
                           horizon: int | None = 252,
                           seed: int = 42) -> tuple[pd.DataFrame, dict]:
    np.random.seed(seed)
    if horizon is None:
        horizon = len(returns)
    rets = pd.Series(returns).dropna()
    mu, sigma = rets.mean(), rets.std()

    sims = []
    for _ in range(n_sims):
        sim_r = np.random.normal(mu, sigma, horizon)
        sims.append((1 + pd.Series(sim_r)).cumprod())
    sims = pd.DataFrame(sims).T

    final_vals = sims.iloc[-1]
    stats = {
        "mean_final": float(final_vals.mean()),
        "median_final": float(final_vals.median()),
        "worst_5pct": float(np.percentile(final_vals, 5)),
        "best_95pct": float(np.percentile(final_vals, 95)),
        "prob_loss": float((final_vals < 1.0).mean())
    }
    return sims, stats

# ---------- Branded PDF Export ----------
def to_pdf_branded(
    title: str,
    branding: dict,
    kpis: dict,
    sections: dict[str, pd.DataFrame | str],
    insights: list[str] | None = None,
    bt: pd.DataFrame | None = None,
    mr: pd.DataFrame | None = None,
    strategies: dict | None = None
) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=landscape(A4),
                            rightMargin=24, leftMargin=24, topMargin=24, bottomMargin=24)
    styles = getSampleStyleSheet()
    story = []

    def fig_to_img(fig, w=600, h=300):
        png = pio.to_image(fig, format="png", width=w, height=h, scale=2)
        return Image(io.BytesIO(png), width=w/2, height=h/2)

    # --- Report Ordering ---
    report_order = branding.get("report_order", [
        "📑 Executive Summary",
        "📈 Investment Outlook",
        "📊 Key Performance Indicators",
        "📈 Equity Curve & Drawdown",
        "📅 Monthly Returns Heatmap",
        "📉 Rolling Volatility & Sharpe",
        "⚖ Rolling Beta vs Benchmarks",
        "💹 Top 5 Winners & Losers",
        "📊 PnL Distribution Histogram",
        "📈 Exposure Timeline",
        "⚡ Stress Test Scenarios",
        "🎲 Monte Carlo Simulation",
        "🧠 AI Analyst Commentary (Q&A)"
    ])

    # Loop through selected order
    for sec in report_order:
        if sec == "📑 Executive Summary" and branding.get("include_summary", True):
            story.append(Paragraph("Executive Summary", styles["Heading2"]))
            story.append(Paragraph(branding.get("exec_summary_text", "No summary."), styles["Normal"]))
            story.append(Spacer(1, 20))

        elif sec == "📈 Investment Outlook" and branding.get("include_outlook", True):
            story.append(Paragraph("Investment Outlook", styles["Heading2"]))
            story.append(Paragraph(branding.get("outlook_text", "No outlook."), styles["Normal"]))
            story.append(Spacer(1, 20))

        elif sec == "📊 Key Performance Indicators":
            rows = [["Metric","Value"]] + [
                [k, f"{v:.2%}" if isinstance(v,float) and abs(v)<1 else f"{v:,.2f}" if isinstance(v,(int,float)) else str(v)]
                for k,v in kpis.items()
            ]
            t = Table(rows,hAlign="LEFT")
            t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.lightgrey),("GRID",(0,0),(-1,-1),0.25,colors.grey)]))
            story.append(Paragraph("Key Performance Indicators", styles["Heading2"]))
            story.append(t); story.append(Spacer(1,20))

        elif sec == "📈 Equity Curve & Drawdown" and bt is not None:
            story.append(Paragraph("Equity Curve", styles["Heading2"]))
            story.append(fig_to_img(equity_curve(bt))); story.append(Spacer(1,16))
            story.append(Paragraph("Drawdown", styles["Heading2"]))
            story.append(fig_to_img(drawdown(bt))); story.append(Spacer(1,16))

        elif sec == "📅 Monthly Returns Heatmap" and mr is not None:
            story.append(Paragraph("Monthly Returns Heatmap", styles["Heading2"]))
            story.append(fig_to_img(monthly_heatmap(mr))); story.append(Spacer(1,16))

        # … repeat for Stress, Monte Carlo, Benchmarks, etc.

        elif sec == "🧠 AI Analyst Commentary (Q&A)":
            qas = branding.get("selected_qas", [])
            if qas:
                story.append(Paragraph("AI Analyst Commentary", styles["Heading2"]))
                for q, ans in qas:
                    story.append(Paragraph(f"Q: {q}", styles["Normal"]))
                    story.append(Paragraph(f"A: {ans}", styles["Normal"]))
                    story.append(Spacer(1, 8))
                story.append(Spacer(1, 20))

    # Build PDF
    doc.build(story)
    return buf.getvalue()
