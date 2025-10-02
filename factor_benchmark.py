from __future__ import annotations
import numpy as np
import pandas as pd

def align_returns(strategy: pd.Series, benchmark: pd.Series) -> tuple[pd.Series, pd.Series]:
    s = pd.Series(strategy).dropna()
    b = pd.Series(benchmark).dropna()
    j = pd.concat([s, b], axis=1, join="inner").dropna()
    j.columns = ["strategy", "benchmark"]
    return j["strategy"], j["benchmark"]

def beta_alpha(strategy: pd.Series, benchmark: pd.Series) -> tuple[float, float, float]:
    """
    Return (beta, alpha, R²) from OLS regression of strategy returns on benchmark returns.
    """
    s, b = align_returns(strategy, benchmark)
    if len(s) < 3:
        return (np.nan, np.nan, np.nan)
    X = np.vstack([b.values, np.ones_like(b.values)]).T
    beta, alpha = np.linalg.lstsq(X, s.values, rcond=None)[0]
    yhat = beta * b.values + alpha
    ss_res = np.sum((s.values - yhat) ** 2)
    ss_tot = np.sum((s.values - s.values.mean()) ** 2)
    r2 = 1.0 - ss_res / ss_tot if ss_tot != 0 else np.nan
    return (float(beta), float(alpha), float(r2))

def tracking_error(strategy: pd.Series, benchmark: pd.Series) -> float:
    """
    Tracking error = std dev of (strategy - benchmark).
    """
    s, b = align_returns(strategy, benchmark)
    if len(s) < 2:
        return np.nan
    diff = s - b
    return float(diff.std(ddof=1))
