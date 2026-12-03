def arrivals_during(duration: float, cfg, rng) -> int:
    """Poisson number of data units arriving during `duration`."""
    return int(rng.poisson(cfg.arrival_rate * duration))