import pandas as pd

def parse_backtest_excel(path: str) -> pd.DataFrame:
    """
    Parse your custom Excel backtest file into a DataFrame with:
    datetime | equity | returns

    Args:
        path (str): Path to the uploaded Excel file.

    Returns:
        pd.DataFrame with datetime, equity, returns
    """
    try:
        # Load workbook
        xls = pd.ExcelFile(path)

        # ✅ "List of trades" is the main usable sheet
        if "List of trades" not in xls.sheet_names:
            raise ValueError("❌ 'List of trades' sheet not found.")

        df = pd.read_excel(path, sheet_name="List of trades")

        # Normalize column names
        df.columns = [c.strip().lower() for c in df.columns]

        # Ensure datetime column
        if "date/time" in df.columns:
            df["datetime"] = pd.to_datetime(df["date/time"])
        elif "date" in df.columns:
            df["datetime"] = pd.to_datetime(df["date"])
        else:
            raise ValueError("❌ No datetime column found in trades sheet.")

        # Use cumulative PnL as equity
        if "cumulative p&l usdt" in df.columns:
            df["equity"] = df["cumulative p&l usdt"].astype(float)
        elif "cumulative pnl" in df.columns:
            df["equity"] = df["cumulative pnl"].astype(float)
        else:
            raise ValueError("❌ No cumulative PnL column found.")

        # Compute returns
        df["returns"] = df["equity"].pct_change().fillna(0.0)

        return df[["datetime", "equity", "returns"]].dropna()

    except Exception as e:
        print(f"⚠ Error parsing {path}: {e}")
        return pd.DataFrame()
