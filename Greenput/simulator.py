import numpy as np
import pandas as pd

from .traffic import arrivals_during


def run(algorithm, cfg) -> pd.DataFrame:
    """Frame-by-frame simulation. Returns one row per frame."""
    rng = np.random.default_rng(cfg.seed)
    backlog = 0
    rows = []

    for k in range(cfg.n_frames):
        frame_len, power = algorithm(backlog, cfg)
        arrived = arrivals_during(frame_len, cfg, rng)

        sent = backlog                       # both algorithms clear the backlog in the frame
        energy = power * frame_len if backlog > 0 else 0.0
        # Approx. area under the queue curve (for delay via Little's law)
        area = (backlog + arrived) * frame_len / 2

        rows.append({
            "frame": k,
            "backlog_start": backlog,
            "frame_len": frame_len,
            "power": power,
            "energy": energy,
            "arrivals": arrived,
            "sent": sent,
            "area": area,
        })
        backlog = arrived                    # data that arrived waits for the next frame

    return pd.DataFrame(rows)