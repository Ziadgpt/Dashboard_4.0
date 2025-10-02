from __future__ import annotations
import pandas as pd
import numpy as np


def generate_insights(kpis: dict, anomalies: pd.DataFrame | None = None) -> list[str]:
    """
    Generate bullet-point insights from strategy performance and anomalies.

    kpis: dictionary with keys like CAGR, Sharpe, Sortino, Calmar, Max Drawdown, Volatility
    anomalies: optional DataFrame with 'datetime' and 'zscore'
    """
    insights = []

    # --- Performance ---
    if kpis.get("CAGR") is not None and np.isfinite(kpis["CAGR"]):
        if kpis["CAGR"] > 0.15:
            insights.append("Strong annualized growth rate — CAGR above 15%.")
        elif kpis["CAGR"] < 0.05:
            insights.append("Low annualized growth — CAGR under 5%.")

    if kpis.get("Sharpe") is not None and np.isfinite(kpis["Sharpe"]):
        if kpis["Sharpe"] > 1.5:
            insights.append("Risk-adjusted returns are excellent — Sharpe ratio above 1.5.")
        elif kpis["Sharpe"] < 0.5:
            insights.append("Sharpe ratio below 0.5 — strategy risk/return tradeoff is weak.")

    if kpis.get("Sortino") is not None and np.isfinite(kpis["Sortino"]):
        if kpis["Sortino"] > 2.0:
            insights.append("Downside risk is well-controlled — Sortino ratio above 2.0.")
        elif kpis["Sortino"] < 0.8:
            insights.append("Sortino ratio below 0.8 — downside volatility is a concern.")

    # --- Risk & Drawdowns ---
    max_dd = kpis.get("Max Drawdown")
    if max_dd is not None and np.isfinite(max_dd):
        if abs(max_dd) > 0.3:
            insights.append("Significant drawdowns observed — over 30%.")
        elif abs(max_dd) < 0.1:
            insights.append("Very shallow drawdowns — under 10%.")

    vol = kpis.get("Volatility")
    if vol is not None and np.isfinite(vol):
        if vol > 0.25:
            insights.append("High annualized volatility — above 25%.")
        elif vol < 0.1:
            insights.append("Low volatility profile — below 10%.")

    # --- Anomalies ---
    if anomalies is not None and not anomalies.empty:
        n_anom = len(anomalies)
        if n_anom > 5:
            insights.append(f"{n_anom} anomalies detected — possible unstable performance.")
        else:
            insights.append("Few anomalies detected — performance is stable.")

        avg_z = anomalies["zscore"].abs().mean()
        if avg_z and avg_z > 5:
            insights.append("Large anomaly magnitudes — extreme spikes detected.")

    # --- Final fallback ---
    if not insights:
        insights.append("Performance metrics are neutral; no major red flags or highlights.")

    return insights

def generate_executive_summary(kpis: dict, insights: list[str] | None = None) -> str:
    """
    Create a human-readable investor-style executive summary.
    """
    cagr = kpis.get("CAGR")
    sharpe = kpis.get("Sharpe")
    maxdd = kpis.get("Max Drawdown")
    vol = kpis.get("Volatility")

    lines = []

    if cagr is not None:
        lines.append(f"The strategy delivered an annualized return of {cagr:.2%}, "
                     f"which is {'strong' if cagr > 0.15 else 'modest'} compared to typical benchmarks.")

    if sharpe is not None:
        lines.append(f"The Sharpe ratio of {sharpe:.2f} indicates "
                     f"{'excellent risk-adjusted performance' if sharpe > 1.5 else 'reasonable efficiency'}.")

    if maxdd is not None:
        lines.append(f"Maximum drawdown reached {maxdd:.2%}, "
                     f"{'manageable for most investors' if maxdd > -0.25 else 'a potential concern'}.")

    if vol is not None:
        lines.append(f"Volatility was {vol:.2%}, "
                     f"{'indicating steady returns' if vol < 0.2 else 'reflecting higher market risk'}.")

    if insights:
        lines.append("Key AI Analyst Insights:")
        for ins in insights:
            lines.append(f"- {ins}")

    return " ".join(lines)


def generate_investment_outlook(kpis: dict, market_context: dict | None = None) -> str:
    """
    Generate a forward-looking AI Investment Outlook.

    Parameters
    ----------
    kpis : dict
        Performance stats (CAGR, Sharpe, Max Drawdown, Volatility, etc.).
    market_context : dict
        Optional macro context (e.g., volatility regime, benchmark trends).
    """
    lines = []

    cagr = kpis.get("CAGR")
    sharpe = kpis.get("Sharpe")
    vol = kpis.get("Volatility")

    # Base tone from performance
    if sharpe and sharpe > 1.5:
        lines.append("The strategy is well-positioned to continue delivering attractive risk-adjusted returns.")
    elif sharpe and sharpe < 1.0:
        lines.append(
            "Future performance may depend heavily on market regime shifts, given modest risk-adjusted efficiency.")

    if vol and vol > 0.25:
        lines.append("Volatility is elevated, suggesting periods of sharper drawdowns are possible.")
    elif vol and vol < 0.15:
        lines.append("Low realized volatility indicates stable behavior, which may appeal to conservative investors.")

    if cagr and cagr > 0.20:
        lines.append(
            "Strong historical growth suggests significant upside potential if market conditions remain supportive.")
    elif cagr and cagr < 0.08:
        lines.append("Growth has been modest; diversification or risk overlays may be required to enhance returns.")

    # Add macro context if provided
    if market_context:
        if "vol_regime" in market_context:
            if market_context["vol_regime"] == "high":
                lines.append("Given the current high-volatility environment, the strategy’s robustness will be tested.")
            else:
                lines.append("The current low-volatility environment may continue to favor stable performance.")
        if "benchmark_trend" in market_context:
            lines.append(f"Relative to benchmarks, the strategy is expected to {market_context['benchmark_trend']}.")

    return " ".join(lines)

import pandas as pd

def generate_insights(kpis: dict, anomalies=None, returns=None) -> list[str]:
    insights = []
    if kpis.get("Sharpe", 0) > 1.5:
        insights.append("Sharpe ratio indicates strong risk-adjusted performance.")
    if kpis.get("Max Drawdown", 0) < -0.25:
        insights.append("Drawdown exceeded 25%, a potential risk factor.")
    if anomalies is not None and not anomalies.empty:
        insights.append(f"{len(anomalies)} anomalies detected, often during high volatility periods.")
    return insights

def generate_narrative(kpis: dict, anomalies=None, returns=None) -> str:
    cagr = kpis.get("CAGR")
    sharpe = kpis.get("Sharpe")
    maxdd = kpis.get("Max Drawdown")
    text = "The strategy "
    if cagr:
        text += f"delivered an annualized return of {cagr:.2%}, "
    if sharpe:
        text += f"with a Sharpe ratio of {sharpe:.2f}, "
    if maxdd:
        text += f"and a maximum drawdown of {maxdd:.2%}. "
    if anomalies is not None and not anomalies.empty:
        text += f"It experienced {len(anomalies)} anomalies, mostly during volatile regimes. "
    return text.strip()

def answer_question(question: str, kpis: dict, anomalies=None, returns=None) -> str:
    q = question.lower()
    if "drawdown" in q:
        return f"The maximum drawdown was {kpis.get('Max Drawdown', 0):.2%}."
    elif "sharpe" in q or "risk-adjusted" in q:
        return f"The Sharpe ratio was {kpis.get('Sharpe', 0):.2f}, indicating {'strong' if kpis.get('Sharpe',0)>1.5 else 'modest'} risk-adjusted returns."
    elif "anomal" in q and anomalies is not None:
        return f"There were {len(anomalies)} anomalies detected in the strategy."
    elif "2022" in q and returns is not None:
        try:
            yr = returns.copy()
            yr["year"] = pd.to_datetime(yr["datetime"]).dt.year
            r2022 = yr.loc[yr["year"]==2022,"returns"].sum()
            return f"In 2022, total return was {r2022:.2%}, driven by market volatility."
        except:
            return "Unable to compute 2022 performance."
    else:
        return "I don’t have enough context to answer that. Try asking about drawdowns, Sharpe, anomalies, or a specific year."
