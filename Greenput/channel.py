import math


def rate(power: float, cfg) -> float:
    """Shannon rate: B * log2(1 + P/N)  (data units per unit time)."""
    return cfg.bandwidth * math.log2(1 + power / cfg.noise)


def power_for_rate(r: float, cfg) -> float:
    """Inverse of Shannon: power needed to achieve rate r."""
    return cfg.noise * (2 ** (r / cfg.bandwidth) - 1)


def r_max(cfg) -> float:
    return rate(cfg.p_max, cfg)