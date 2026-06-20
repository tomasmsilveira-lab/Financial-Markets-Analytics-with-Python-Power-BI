# portfolio_data_download.py

import os
from datetime import datetime

import pandas as pd
import yfinance as yf


# ---------- 1. Configuration ----------

TICKERS = [
    "AAPL", "MSFT", "JPM", "PG", "CAT", "NVDA", "ROST",
    "NESN.SW", "SAP.DE", "SAN.PA", "IBE.MC", "RYAAY", "ASM.AS",
    "7203.T", "6758.T",
    "INFY", "VALE", "MELI"
]

START_DATE = "2020-01-01"
END_DATE = "2025-12-31"

DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)


# ---------- 2. Helper: download adjusted close prices ----------

def fetch_adjusted_close_prices(
    tickers: list[str],
    start_date: str,
    end_date: str
) -> pd.DataFrame:
    """
    Download daily adjusted close prices for a list of tickers.
    Returns a DataFrame with Date index and one column per ticker.
    """
    df = yf.download(
        tickers=tickers,
        start=start_date,
        end=end_date,
        interval="1d",
        auto_adjust=True,
        progress=False,
        group_by="ticker"
    )

    print("Raw downloaded columns:", df.columns)

    # If multiple tickers: MultiIndex columns (ticker, field)
    if isinstance(df.columns, pd.MultiIndex):
        # Take the 'Close' field for each ticker
        close = df.xs("Close", axis=1, level=1)
    else:
        # Single ticker, standard DataFrame
        if "Close" in df.columns:
            close = df[["Close"]].copy()
        else:
            # Already just prices per ticker
            close = df.copy()

    close.index = pd.to_datetime(close.index)
    close.sort_index(inplace=True)
    close = close.dropna(how="all")

    print("Cleaned price columns:", close.columns)
    print("Cleaned prices head:")
    print(close.head())

    return close

# ---------- 4. Compute returns and portfolio series ----------

def compute_asset_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """
    Compute daily simple returns for each asset from price data.
    """
    returns = prices.pct_change().dropna(how="all")
    print("DEBUG returns.describe():")
    print(returns.describe())
    return returns


def compute_portfolio_series(
    asset_returns: pd.DataFrame,
    weights: dict[str, float],
    initial_value: float = 10_000.0
) -> pd.DataFrame:
    """
    Given asset daily returns and a weights dict, compute:
    - portfolio daily return
    - cumulative return
    - portfolio value over time
    """
    # Align weights with columns
    w = pd.Series(weights).reindex(asset_returns.columns).fillna(0.0)

    # Portfolio daily returns: weighted sum across columns
    port_ret = (asset_returns * w).sum(axis=1)

    # Cumulative return series
    cum_ret = (1 + port_ret).cumprod() - 1

    # Portfolio value series
    port_value = initial_value * (1 + cum_ret)

    df = pd.DataFrame({
        "portfolio_return": port_ret,
        "portfolio_cum_return": cum_ret,
        "portfolio_value": port_value,
    })
    return df

# Equal weights for now
WEIGHTS = {ticker: 1 / len(TICKERS) for ticker in TICKERS}


def compute_simple_risk_metrics(
    portfolio_returns: pd.Series,
    trading_days: int = 252
) -> dict:
    """
    Simple, robust risk metrics computed directly from daily returns.
    """
    r = portfolio_returns.dropna()

    # Total return via cumulative product of (1 + r)
    cum_ret = (1.0 + r).cumprod()
    total_return = float(cum_ret.iloc[-1] - 1.0)

    n_days = r.shape[0]
    annual_return = (1.0 + total_return) ** (trading_days / n_days) - 1.0

    daily_vol = float(r.std())
    annual_volatility = daily_vol * (trading_days ** 0.5)

    # Historical daily VaR at 95%
    var_95 = float(r.quantile(0.05))

    return {
        "total_return": total_return,
        "annual_return": annual_return,
        "annual_volatility": annual_volatility,
        "var_95_daily": var_95,
    }

def compute_asset_level_metrics(
    asset_returns: pd.DataFrame,
    trading_days: int = 252
) -> pd.DataFrame:
    """
    Compute per-asset annualized return and volatility from daily returns.
    """
    r = asset_returns.dropna(how="all")

    # Mean daily return and daily volatility per asset (column-wise)
    mean_daily = r.mean()
    std_daily = r.std()

    annual_return = (1.0 + mean_daily) ** trading_days - 1.0
    annual_volatility = std_daily * (trading_days ** 0.5)

    summary = pd.DataFrame({
        "mean_daily_return": mean_daily,
        "std_daily_return": std_daily,
        "annual_return": annual_return,
        "annual_volatility": annual_volatility,
    })

    summary.index.name = "ticker"
    return summary.reset_index()

# ---------- 3. Main script: download and save ----------
def main():
    print(f"Downloading data for {len(TICKERS)} tickers...")
    prices = fetch_adjusted_close_prices(TICKERS, START_DATE, END_DATE)

    print("Sample of downloaded prices:")
    print(prices.head())
    print("Prices columns:", list(prices.columns))

    print("Prices describe():")
    print(prices.describe())

    # Save raw prices (for Power BI later)
    prices_path = os.path.join(DATA_DIR, "asset_prices_raw.csv")
    prices.to_csv(prices_path, index=True)
    print(f"Saved adjusted prices to: {prices_path}")

    # Use prices directly for returns
    asset_returns = compute_asset_returns(prices)
    print("Sample of asset returns:")
    print(asset_returns.head())

    returns_path = os.path.join(DATA_DIR, "asset_returns.csv")
    asset_returns.to_csv(returns_path, index=True)
    print(f"Saved asset returns to: {returns_path}")

    # Build weights from prices.columns (to ensure alignment)
    weights_series = pd.Series({ticker: 1 / len(prices.columns) for ticker in prices.columns})
    print("Weights used in portfolio:")
    print(weights_series)

        # Compute asset-level summary metrics
    asset_summary = compute_asset_level_metrics(asset_returns, trading_days=252)
    asset_summary_path = os.path.join(DATA_DIR, "asset_summary.csv")
    asset_summary.to_csv(asset_summary_path, index=False)
    print(f"Saved asset summary metrics to: {asset_summary_path}")
    print("Sample of asset summary:")
    print(asset_summary.head())

    portfolio_ts = compute_portfolio_series(asset_returns, weights_series.to_dict(), initial_value=10_000.0)
    portfolio_ts_path = os.path.join(DATA_DIR, "portfolio_timeseries.csv")
    portfolio_ts.to_csv(portfolio_ts_path, index=True)
    print(f"Saved portfolio time series to: {portfolio_ts_path}")

    print("Sample of portfolio time series:")
    print(portfolio_ts.head())

    print("Stats of portfolio_return:")
    print(portfolio_ts["portfolio_return"].describe())

    print("About to compute risk metrics...")
    metrics = compute_simple_risk_metrics(
        portfolio_returns=portfolio_ts["portfolio_return"],
        trading_days=252
    )

    metrics_df = pd.DataFrame([metrics])
    metrics_path = os.path.join(DATA_DIR, "portfolio_summary.csv")
    metrics_df.to_csv(metrics_path, index=False)

if __name__ == "__main__":
    main()
