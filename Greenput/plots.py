import plotly.graph_objects as go
from plotly.subplots import make_subplots

from .channel import power_for_rate

NORMAL = "Normal (always full power)"
GREEN = "Greenput (saves power)"
ORANGE, GREEN_C = "#C8641E", "#2E7D5B"


def min_energy_per_unit(cfg):
    return power_for_rate(cfg.arrival_rate, cfg) / cfg.arrival_rate


def tmax_figure(sweep_df, cfg):
    """Energy and waiting time for different waiting-time limits (Tmax)."""
    fig = make_subplots(rows=1, cols=2, subplot_titles=(
        "Energy used per unit of data (lower is better)",
        "Average waiting time of data (lower is better)"))
    x = sweep_df.index
    fig.add_trace(go.Scatter(x=x, y=sweep_df["energy_per_unit"], mode="lines+markers",
                             line=dict(color=GREEN_C)), row=1, col=1)
    fig.add_hline(y=min_energy_per_unit(cfg), line_dash="dash", row=1, col=1,
                  annotation_text="lowest possible", annotation_position="top left")
    fig.add_trace(go.Scatter(x=x, y=sweep_df["avg_delay"], mode="lines+markers",
                             line=dict(color=ORANGE)), row=1, col=2)
    for c in (1, 2):
        fig.update_xaxes(title_text="Waiting-time limit (Tmax)", row=1, col=c)
    fig.update_yaxes(title_text="Energy per unit of data", row=1, col=1)
    fig.update_yaxes(title_text="Waiting time (time units)", row=1, col=2)
    fig.update_layout(height=420, showlegend=False)
    return fig


def backlog_figure(df_full, df_green, n=150):
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=df_full["backlog_start"][:n], name=NORMAL, line=dict(color=ORANGE)))
    fig.add_trace(go.Scatter(y=df_green["backlog_start"][:n], name=GREEN, line=dict(color=GREEN_C)))
    fig.update_layout(title="Amount of data waiting in the queue over time",
                      xaxis_title="Time slot number", yaxis_title="Amount of data waiting",
                      height=420, legend=dict(orientation="h", y=-0.25))
    return fig


def compare_figure(summary_df):
    fig = make_subplots(rows=1, cols=2, subplot_titles=(
        "Energy used per unit of data (lower is better)",
        "Average waiting time of data (lower is better)"))
    names = [NORMAL if n == "full_power" else GREEN for n in summary_df.index]
    colors = [ORANGE if n == "full_power" else GREEN_C for n in summary_df.index]
    fig.add_trace(go.Bar(x=names, y=summary_df["energy_per_unit"], marker_color=colors,
                         text=summary_df["energy_per_unit"].round(2), textposition="outside"), row=1, col=1)
    fig.add_trace(go.Bar(x=names, y=summary_df["avg_delay"], marker_color=colors,
                         text=summary_df["avg_delay"].round(2), textposition="outside"), row=1, col=2)
    fig.update_yaxes(title_text="Energy per unit of data", row=1, col=1)
    fig.update_yaxes(title_text="Waiting time (time units)", row=1, col=2)
    fig.update_layout(height=420, showlegend=False)
    return fig


def bill_figure(savings_df):
    """Rupees saved per month versus the waiting time, one point per Tmax."""
    fig = go.Figure(go.Scatter(
        x=savings_df["avg_delay"], y=savings_df["saved_month"], mode="lines+markers+text",
        text=[f"Tmax = {t:g}" for t in savings_df["t_max"]], textposition="top center",
        line=dict(color=GREEN_C)))
    fig.update_layout(title="More money saved means longer waiting time",
                      xaxis_title="Average waiting time of data (time units)",
                      yaxis_title="Money saved per month (Rs)", height=420)
    return fig