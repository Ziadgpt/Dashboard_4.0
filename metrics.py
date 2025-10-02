# metrics.py
import pandas as pd
import numpy as np

# ---------- Data Preprocessing ----------
# metrics.py (improved loader)
def load_backtest_excel(file) -> pd.DataFrame:
    """
    Load backtest Excel file and normalize columns into:
    datetime, equity, returns, pnl (if available).
    """
    try:
        sheets = pd.read_excel(file, sheet_name=None)
    except Exception as e:
        raise ValueError(f"❌ Could not read Excel file: {e}")

    bt = None
    for sheet, df in sheets.items():
        df = df.copy()

        # Try to find a datetime column
        date_cols = [c for c in df.columns if str(c).lower() in ["datetime", "date", "time"]]
        if not date_cols:
            continue

        df.rename(columns={date_cols[0]: "datetime"}, inplace=True)
        df["datetime"] = pd.to_datetime(df["datetime"], errors="coerce")
        df = df.dropna(subset=["datetime"])

        # Detect equity / pnl / close
        if any(c.lower() == "equity" for c in df.columns):
            df.rename(columns={c: "equity" for c in df.columns if c.lower() == "equity"}, inplace=True)
            df["returns"] = df["equity"].pct_change().fillna(0)
            bt = df
            break
        elif any(c.lower() == "pnl" for c in df.columns):
            df.rename(columns={c: "pnl" for c in df.columns if c.lower() == "pnl"}, inplace=True)
            df["equity"] = df["pnl"].cumsum()
            df["returns"] = df["equity"].pct_change().fillna(0)
            bt = df
            break
        elif any(c.lower() in ["close", "adj close"] for c in df.columns):
            price_col = [c for c in df.columns if c.lower() in ["close", "adj close"]][0]
            df["returns"] = df[price_col].pct_change().fillna(0)
            df["equity"] = (1 + df["returns"]).cumprod()
            bt = df
            break

    if bt is None:
        raise ValueError("❌ No suitable sheet with datetime + equity/pnl/close found.")

    return bt

# ---------- KPI Calculations ----------
import numpy as np
import pandas as pd
from scipy.stats import skew, kurtosis

def compute_kpis(bt: pd.DataFrame) -> dict:
    """Compute advanced metrics for strategy evaluation."""
    if bt is None or "returns" not in bt.columns:
        return {}

    rets = bt["returns"].dropna()
    equity = (1 + rets).cumprod()

    # --- Core metrics ---
    total_return = equity.iloc[-1] - 1
    cagr = (equity.iloc[-1] ** (252 / len(rets))) - 1 if len(rets) > 0 else 0
    vol = rets.std() * np.sqrt(252)
    sharpe = (rets.mean() * 252) / vol if vol > 0 else 0
    roll_max = equity.cummax()
    dd = (equity / roll_max - 1).min()

    # --- Risk-adjusted ---
    calmar = cagr / abs(dd) if dd < 0 else np.nan
    downside = rets[rets < 0].std() * np.sqrt(252)
    sortino = (rets.mean() * 252) / downside if downside > 0 else 0

    # --- Distribution metrics ---
    skewness = skew(rets)
    kurt = kurtosis(rets)
    var95 = np.percentile(rets, 5)
    cvar95 = rets[rets <= var95].mean()

    # --- Consistency ---
    win_rate = (rets > 0).mean()
    profit_factor = abs(rets[rets > 0].sum() / rets[rets < 0].sum()) if (rets < 0).sum() != 0 else np.nan
    avg_win = rets[rets > 0].mean()
    avg_loss = rets[rets < 0].mean()

    return {
        "Total Return": float(total_return),
        "CAGR": float(cagr),
        "Volatility": float(vol),
        "Sharpe": float(sharpe),
        "Sortino": float(sortino),
        "Max Drawdown": float(dd),
        "Calmar": float(calmar),
        "Skewness": float(skewness),
        "Kurtosis": float(kurt),
        "VaR 95%": float(var95),
        "CVaR 95%": float(cvar95),
        "Win Rate": float(win_rate),
        "Profit Factor": float(profit_factor),
        "Avg Win": float(avg_win),
        "Avg Loss": float(avg_loss)
    }

# ---------- Monthly Returns ----------
def compute_monthly_returns(bt: pd.DataFrame) -> pd.DataFrame:
    """Aggregate daily returns into monthly return heatmap format."""
    if "returns" not in bt.columns or "datetime" not in bt.columns:
        return pd.DataFrame()

    df = bt.copy()
    df["Year"] = df["datetime"].dt.year
    df["Month"] = df["datetime"].dt.strftime("%b")

    monthly = df.groupby(["Year","Month"])["returns"].apply(lambda x: (1+x).prod()-1)
    return monthly.unstack().fillna(0)

# ---------- Anomalies ----------
def detect_anomalies(bt: pd.DataFrame, z_thresh: float = 3.0) -> pd.DataFrame:
    """Detect anomalies in returns based on z-score threshold."""
    if "returns" not in bt.columns:
        return pd.DataFrame()

    rets = bt["returns"]
    z = (rets - rets.mean()) / (rets.std() if rets.std() > 0 else 1)
    anomalies = bt.loc[z.abs() > z_thresh].copy()
    anomalies["zscore"] = z[z.abs() > z_thresh]
    return anomalies
