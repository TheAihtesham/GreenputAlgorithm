from dataclasses import replace
import pytest

from Greenput.config import Config
from Greenput.channel import rate, power_for_rate
from Greenput.algorithm import full_power, greenput
from Greenput.simulator import run
from Greenput.metrics import summarize

cfg = Config(n_frames=3000)


def test_shannon_known_value():
    assert rate(15, cfg) == pytest.approx(4.0)       # log2(16) = 4


def test_power_for_rate_is_inverse():
    assert power_for_rate(rate(7.3, cfg), cfg) == pytest.approx(7.3)


def test_no_arrivals_means_no_energy():
    df = run(greenput, replace(cfg, arrival_rate=0.0))
    assert df["energy"].sum() == 0
    assert df["backlog_start"].sum() == 0


def test_data_is_conserved():
    df = run(greenput, cfg)
    assert df["sent"].sum() + df["arrivals"].iloc[-1] == df["arrivals"].sum()


def test_power_never_exceeds_max():
    df = run(greenput, cfg)
    assert df["power"].max() <= cfg.p_max + 1e-9


def test_tmax_zero_equals_baseline():
    a = run(full_power, replace(cfg, t_max=0.0))
    b = run(greenput, replace(cfg, t_max=0.0))
    assert a["energy"].sum() == pytest.approx(b["energy"].sum())


def test_greenput_saves_energy_with_similar_throughput():
    base = summarize(run(full_power, cfg))
    green = summarize(run(greenput, cfg))
    assert green["energy_per_unit"] < base["energy_per_unit"]
    assert green["throughput"] == pytest.approx(base["throughput"], rel=0.1)