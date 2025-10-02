from __future__ import annotations
import numpy as np
import pandas as pd

SCENARIOS = {
    "Shock -5% day": {"type": "single_day", "shock": -0.05, "day": 0},
    "Shock -10% day": {"type": "single_day", "shock": -0.10, "day": 0},
    "Weekly -15%": {"type": "window", "shock": -0.15, "length": 5},
}

def apply_scenario(returns: pd.Series, scenario: dict) -> pd.Series:
    """
    Apply a predefined stress scenario to returns.
    """
    r = pd.Series(returns).dropna().astype(float).copy()
    if r.empty:
        return r

    if scenario["type"] == "single_day":
        day = min(max(0, scenario.get("day", 0)), len(r)-1)
        r.iloc[day] += float(scenario["shock"])
        return r

    if scenario["type"] == "window":
        L = int(scenario.get("length", 5))
        L = min(L, len(r))
        shock = float(scenario["shock"]) / L
        r.iloc[:L] += shock
        return r

    return r

def equity_from_returns(returns: pd.Series, start_equity: float = 100.0) -> pd.Series:
    """
    Convert returns series to equity curve.
    """
    r = pd.Series(returns).fillna(0.0)
    eq = start_equity * (1.0 + r).cumprod()
    return eq
