from __future__ import annotations
import numpy as np
import pandas as pd
from scipy.stats import norm

def var_es(returns: pd.Series, alpha: float = 0.95, method: str = "historical") -> tuple[float, float]:
    """
    Compute Value-at-Risk (VaR) and Expected Shortfall (ES) at a confidence level.
    Returns values as NEGATIVE numbers (losses).
    """
    r = pd.Series(returns).dropna().astype(float)
    if r.empty:
        return (np.nan, np.nan)

    if method == "gaussian":
        mu, sigma = float(r.mean()), float(r.std(ddof=1))
        if sigma == 0 or not np.isfinite(sigma):
            return (np.nan, np.nan)
        z = norm.ppf(1 - alpha)
        var = mu + z * sigma
        es = mu - sigma * norm.pdf(z) / (1 - alpha)
        return (min(var, 0.0), min(es, 0.0))

    # historical method
    q = r.quantile(1 - alpha)
    tail = r[r <= q]
    es = tail.mean() if not tail.empty else np.nan
    return (min(q, 0.0), min(es, 0.0))

def kelly_fraction(returns: pd.Series) -> float:
    """
    Approximate Kelly fraction using mean/variance of returns.
    """
    r = pd.Series(returns).dropna().astype(float)
    if len(r) < 2:
        return np.nan
    mu, var = float(r.mean()), float(r.var(ddof=1))
    if var <= 0:
        return np.nan
    return mu / var

def dist_stats(returns: pd.Series) -> dict:
    """
    Compute distribution statistics: mean, std, skew, kurtosis.
    """
    r = pd.Series(returns).dropna().astype(float)
    if r.empty:
        return {"mean": np.nan, "std": np.nan, "skew": np.nan, "kurtosis": np.nan}
    return {
        "mean": float(r.mean()),
        "std": float(r.std(ddof=1)),
        "skew": float(r.skew()),
        "kurtosis": float(r.kurtosis())
    }
