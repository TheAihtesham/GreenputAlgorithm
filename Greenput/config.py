from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    # Channel (normalized units)
    bandwidth: float = 1.0      # B
    noise: float = 1.0          # N (noise power)
    p_max: float = 15.0         # maximum transmit power

    # Traffic
    arrival_rate: float = 2.0   # average data units arriving per unit time

    # Greenput
    t_max: float = 5.0          # Tmax threshold (time units)
    tau_min: float = 1.0        # length of an idle frame (empty queue)

    # Simulation
    n_frames: int = 5000
    seed: int = 42