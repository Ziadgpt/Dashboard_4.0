import numpy as np
import pandas as pd

def monte_carlo_simulation(returns: pd.Series, n_sims: int = 1000, horizon: int | None = None, seed: int = 42):
    """
    Run Monte Carlo simulations on strategy returns.

    Parameters
    ----------
    returns : pd.Series
        Historical daily returns of the strategy.
    n_sims : int
        Number of simulated paths.
    horizon : int
        Simulation horizon (days). If None, use len(returns).
    seed : int
        Random seed for reproducibility.

    Returns
    -------
    sims : pd.DataFrame
        Simulated equity curves.
    stats : dict
        Distribution metrics: mean, median, worst 5%, prob loss, etc.
    """
    np.random.seed(seed)

    if horizon is None:
        horizon = len(returns)

    mu, sigma = returns.mean(), returns.std()

    sims = []
    for _ in range(n_sims):
        sim_returns = np.random.normal(mu, sigma, horizon)
        sim_equity = (1 + pd.Series(sim_returns)).cumprod()
        sims.append(sim_equity)

    sims = pd.DataFrame(sims).T

    final_vals = sims.iloc[-1]
    stats = {
        "mean_final": final_vals.mean(),
        "median_final": final_vals.median(),
        "worst_5pct": np.percentile(final_vals, 5),
        "best_95pct": np.percentile(final_vals, 95),
        "prob_loss": (final_vals < 1.0).mean()
    }
    return sims, stats
