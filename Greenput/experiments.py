from dataclasses import replace
import pandas as pd

from .algorithm import full_power, greenput
from .simulator import run
from .metrics import summarize


def compare(cfg, seeds=range(10)):
    """Greenput vs full-power, averaged over several seeds."""
    rows = []
    for name, alg in [("full_power", full_power), ("greenput", greenput)]:
        for s in seeds:
            m = summarize(run(alg, replace(cfg, seed=s)))
            rows.append({"algorithm": name, "seed": s, **m})
    return pd.DataFrame(rows).groupby("algorithm").mean(numeric_only=True).drop(columns="seed")


def sweep_tmax(cfg, tmax_values, seeds=range(10)):
    """Energy / delay / throughput of Greenput for different Tmax values."""
    rows = []
    for t in tmax_values:
        for s in seeds:
            m = summarize(run(greenput, replace(cfg, t_max=t, seed=s)))
            rows.append({"t_max": t, **m})
    return pd.DataFrame(rows).groupby("t_max").mean()


if __name__ == "__main__":
    from .config import Config
    cfg = Config()
    print("=== Greenput vs Full power ===")
    print(compare(cfg).round(3))
    print("\n=== Effect of Tmax ===")
    print(sweep_tmax(cfg, [0, 1, 2, 5, 10, 20]).round(3))