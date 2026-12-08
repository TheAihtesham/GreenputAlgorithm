import pytest
import pandas as pd

from Greenput.bill import BillInputs, estimate_bill, savings_vs_tmax


def test_known_example():
    inp = BillInputs(device_watts=20, n_devices=1, hours_per_day=24, tariff=8, transmit_share=1.0, days=30)
    r = estimate_bill(inp, 0.5)
    assert r["kwh_month"] == pytest.approx(14.4)
    assert r["bill_without"] == pytest.approx(115.2)
    assert r["saved_month"] == pytest.approx(57.6)
    assert r["bill_with"] == pytest.approx(57.6)


def test_zero_saving_means_zero_rupees_saved():
    assert estimate_bill(BillInputs(), 0.0)["saved_month"] == 0


def test_zero_transmit_share_means_no_saving():
    assert estimate_bill(BillInputs(transmit_share=0.0), 0.5)["saved_month"] == 0


def test_scales_linearly_with_devices():
    one = estimate_bill(BillInputs(n_devices=1), 0.4)["saved_month"]
    ten = estimate_bill(BillInputs(n_devices=10), 0.4)["saved_month"]
    assert ten == pytest.approx(10 * one)


def test_negative_input_rejected():
    with pytest.raises(ValueError):
        estimate_bill(BillInputs(tariff=-1), 0.5)


def test_savings_vs_tmax_baseline_is_zero():
    sweep = pd.DataFrame({"avg_power": [7.5, 4.8, 3.4], "avg_delay": [0.75, 1.0, 5.0]}, index=[0, 1, 5])
    out = savings_vs_tmax(sweep, BillInputs())
    assert out["saved_month"].iloc[0] == 0
    assert out["saved_month"].is_monotonic_increasing