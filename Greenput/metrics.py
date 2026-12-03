def summarize(df) -> dict:
    total_time = df["frame_len"].sum()
    total_sent = df["sent"].sum()
    total_energy = df["energy"].sum()
    return {
        "total_energy": total_energy,
        "energy_per_unit": total_energy / total_sent if total_sent else float("nan"),
        "avg_power": total_energy / total_time,
        "throughput": total_sent / total_time,
        "avg_delay": df["area"].sum() / df["arrivals"].sum() if df["arrivals"].sum() else float("nan"),
    }