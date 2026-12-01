import numpy as np
import pandas as pd

def annualized_return(equity: pd.Series) -> float:
    if len(equity) < 2:
        return 0.0
    total_return = equity.iloc[-1] / equity.iloc[0]
    years = max((equity.index[-1] - equity.index[0]).days / 365.25, 1 / 365.25)
    return total_return ** (1 / years) - 1


def sharpe_ratio(returns: pd.Series) -> float:
    volatility = returns.std()
    if volatility == 0 or np.isnan(volatility):
        return 0.0
    return (returns.mean() / volatility) * np.sqrt(252)
