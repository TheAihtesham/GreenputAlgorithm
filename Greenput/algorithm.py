from .channel import r_max, power_for_rate


def full_power(backlog: float, cfg):
    """Baseline (dynamic frame sizing): frame = time to clear backlog, always max power."""
    if backlog <= 0:
        return cfg.tau_min, 0.0
    return backlog / r_max(cfg), cfg.p_max


def greenput(backlog: float, cfg):
    """
    Greenput (TODO: verify exact rules against the paper).
    - If time to clear the backlog at max power >= Tmax: behave like the baseline.
    - Otherwise: stretch the frame to Tmax and lower the power so the
      backlog is just cleared by the end of the frame (power-saving mode).
    """
    if backlog <= 0:
        return cfg.tau_min, 0.0
    t_clear = backlog / r_max(cfg)
    if t_clear >= cfg.t_max:
        return t_clear, cfg.p_max
    return cfg.t_max, power_for_rate(backlog / cfg.t_max, cfg)