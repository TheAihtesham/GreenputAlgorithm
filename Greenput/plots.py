# Greenput/plots.py
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from .channel import power_for_rate


def min_energy_per_unit(cfg):
    """Theoretical floor: send at exactly the arrival rate all the time."""
    return power_for_rate(cfg.arrival_rate, cfg) / cfg.arrival_rate


def tmax_figure(sweep_df, cfg):
    """Energy per unit and average delay versus Tmax."""
    fig = make_subplots(rows=1, cols=2,
                        subplot_titles=("Energy per data unit vs Tmax",
                                        "Average delay vs Tmax"))
    x = sweep_df.index
    fig.add_trace(go.Scatter(x=x, y=sweep_df["energy_per_unit"], mode="lines+markers",
                             name="Greenput"), row=1, col=1)
    fig.add_hline(y=min_energy_per_unit(cfg), line_dash="dash", row=1, col=1,
                  annotation_text="theoretical minimum")
    fig.add_trace(go.Scatter(x=x, y=sweep_df["avg_delay"], mode="lines+markers",
                             name="Greenput delay", showlegend=False), row=1, col=2)
    fig.update_xaxes(title_text="Tmax", row=1, col=1)
    fig.update_xaxes(title_text="Tmax", row=1, col=2)
    fig.update_yaxes(title_text="Energy per unit", row=1, col=1)
    fig.update_yaxes(title_text="Delay (time units)", row=1, col=2)
    fig.update_layout(height=420, showlegend=False)
    return fig


def backlog_figure(df_full, df_green, n=150):
    """Backlog at the start of each frame (first n frames)."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=df_full["backlog_start"][:n], name="Full power"))
    fig.add_trace(go.Scatter(y=df_green["backlog_start"][:n], name="Greenput"))
    fig.update_layout(title="Backlog over time (stability check)",
                      xaxis_title="Frame number", yaxis_title="Backlog (data units)",
                      height=420)
    return fig


def compare_figure(summary_df):
    """Bar chart: Greenput vs full power."""
    fig = make_subplots(rows=1, cols=2,
                        subplot_titles=("Energy per unit", "Average delay"))
    names = list(summary_df.index)
    fig.add_trace(go.Bar(x=names, y=summary_df["energy_per_unit"]), row=1, col=1)
    fig.add_trace(go.Bar(x=names, y=summary_df["avg_delay"]), row=1, col=2)
    fig.update_layout(height=420, showlegend=False)
    return fig


if __name__ == "__main__":
    from .config import Config
    from .algorithm import full_power, greenput
    from .simulator import run
    from .experiments import compare, sweep_tmax

    cfg = Config()
    tmax_figure(sweep_tmax(cfg, [0, 1, 2, 5, 10, 20]), cfg).show()
    backlog_figure(run(full_power, cfg), run(greenput, cfg)).show()
    compare_figure(compare(cfg)).show()