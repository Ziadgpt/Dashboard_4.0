import pandas as pd

def detect_anomalies(bt: pd.DataFrame, threshold: float = 3.0) -> pd.DataFrame:
    if bt is None or "returns" not in bt.columns:
        return pd.DataFrame()

    rets = bt["returns"].fillna(0)
    mean, std = rets.mean(), rets.std()
    z = (rets - mean) / (std if std > 0 else 1)

    anomalies = bt.loc[abs(z) > threshold].copy()
    anomalies["z_score"] = z[abs(z) > threshold]
    return anomalies
