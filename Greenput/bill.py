from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class BillInputs:
    device_watts: float = 20.0      # power drawn by ONE device (W)
    n_devices: int = 1              # number of devices / base stations
    hours_per_day: float = 24.0     # hours of operation per day
    tariff: float = 8.0             # Rs per unit (kWh): use your own bill's rate
    transmit_share: float = 0.5     # fraction (0-1) of device power used for transmission
    days: int = 30                  # days in a month


def estimate_bill(inp: BillInputs, saving_ratio: float) -> dict:
    """Monthly bill without and with Greenput.

    saving_ratio = fraction of transmit power saved (0 to 1), taken from the simulation.
    Only the transmit share of the device power is reduced.
    """
    if min(inp.device_watts, inp.n_devices, inp.hours_per_day, inp.tariff, inp.days) < 0:
        raise ValueError("inputs must not be negative")
    if not 0 <= inp.transmit_share <= 1:
        raise ValueError("transmit_share must be between 0 and 1")
    saving_ratio = min(max(saving_ratio, 0.0), 1.0)

    kwh_full = inp.device_watts * inp.n_devices * inp.hours_per_day * inp.days / 1000
    bill_full = kwh_full * inp.tariff
    kwh_saved = kwh_full * inp.transmit_share * saving_ratio
    rupees_saved = kwh_saved * inp.tariff
    return {
        "kwh_month": kwh_full,
        "bill_without": bill_full,
        "kwh_saved_month": kwh_saved,
        "saved_month": rupees_saved,
        "saved_year": rupees_saved * 12,
        "bill_with": bill_full - rupees_saved,
        "percent_of_bill_saved": 100 * rupees_saved / bill_full if bill_full > 0 else 0.0,
    }


def savings_vs_tmax(sweep: pd.DataFrame, inp: BillInputs) -> pd.DataFrame:
    """Rupees saved per month for every Tmax in the sweep (first row = baseline)."""
    base = sweep["avg_power"].iloc[0]
    rows = []
    for t, r in sweep.iterrows():
        ratio = 1 - r["avg_power"] / base
        rows.append({
            "t_max": t,
            "avg_delay": r["avg_delay"],
            "power_saved_pct": 100 * ratio,
            "saved_month": estimate_bill(inp, ratio)["saved_month"],
        })
    return pd.DataFrame(rows)