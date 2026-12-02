"""
Clean, high-contrast Plotly charts with generous margins so text never overlaps.
"""
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

NAVY = "#0F2942"
BLUE = "#1D4ED8"
TEAL = "#0D9488"
AMBER = "#D97706"
RED = "#DC2626"
SLATE = "#64748B"


def apply_clean_layout(fig: go.Figure, title: str = "", height: int = 380) -> go.Figure:
    fig.update_layout(
        template="plotly_white",
        title=dict(text=title, font=dict(size=14, color="#0F172A"), x=0.01, y=0.96),
        height=height,
        margin=dict(l=55, r=35, t=75, b=55),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(size=12, color="#0F172A"),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0.0,
            font=dict(color="#0F172A", size=11),
        ),
        xaxis=dict(showgrid=False, linecolor="#CBD5E1", tickfont=dict(color="#1E293B"), title_font=dict(color="#0F172A")),
        yaxis=dict(gridcolor="#E2E8F0", linecolor="#CBD5E1", tickfont=dict(color="#1E293B"), title_font=dict(color="#0F172A")),
    )
    return fig


def plot_oee_trend(df: pd.DataFrame, target_oee: float = 78.0) -> go.Figure:
    daily = df.groupby("date", as_index=False)[["oee", "availability", "performance", "quality"]].mean()
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=daily["date"], y=daily["oee"], name="OEE (%)", mode="lines", line=dict(color=NAVY, width=2.5)))
    fig.add_trace(go.Scatter(x=daily["date"], y=daily["availability"], name="Availability (%)", mode="lines", line=dict(color=TEAL, width=1.6, dash="dot")))
    fig.add_trace(go.Scatter(x=daily["date"], y=daily["quality"], name="Quality (%)", mode="lines", line=dict(color=BLUE, width=1.6, dash="dash")))
    fig.add_trace(go.Scatter(
        x=[daily["date"].min(), daily["date"].max()],
        y=[target_oee, target_oee],
        name=f"Target OEE ({target_oee}%)",
        mode="lines",
        line=dict(color=RED, width=1.8, dash="dash"),
    ))
    fig.update_yaxes(range=[45, 105], title="Percentage (%)")
    return apply_clean_layout(fig, "OEE & Component Trend", height=380)


def plot_planned_vs_actual(df: pd.DataFrame) -> go.Figure:
    by_line = df.groupby("line", as_index=False)[["planned_units", "good_units", "scrap_units"]].sum()
    by_line["short_line"] = by_line["line"].str.split(" — ").str[0]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=by_line["short_line"], y=by_line["planned_units"], name="Planned Units", marker_color="#94A3B8"))
    fig.add_trace(go.Bar(x=by_line["short_line"], y=by_line["good_units"], name="Good Units", marker_color=BLUE))
    fig.add_trace(go.Bar(x=by_line["short_line"], y=by_line["scrap_units"], name="Scrap Units", marker_color=RED))
    fig.update_layout(barmode="group")
    fig.update_yaxes(title="Units")
    return apply_clean_layout(fig, "Planned vs. Actual Good & Scrap Output", height=380)


def plot_pareto(df: pd.DataFrame, label_col: str, value_col: str, title: str, y_label: str) -> go.Figure:
    grouped = df.groupby(label_col, as_index=False)[value_col].sum().sort_values(value_col, ascending=False)
    grouped["cum_pct"] = grouped[value_col].cumsum() / grouped[value_col].sum() * 100.0

    fig = go.Figure()
    fig.add_trace(go.Bar(x=grouped[label_col], y=grouped[value_col], name=y_label, marker_color=NAVY, yaxis="y1"))
    fig.add_trace(go.Scatter(
        x=grouped[label_col],
        y=grouped["cum_pct"],
        name="Cumulative %",
        mode="lines+markers",
        marker=dict(color=AMBER, size=7),
        line=dict(color=AMBER, width=2.2),
        yaxis="y2",
    ))
    fig.update_layout(
        yaxis=dict(title=y_label, gridcolor="#E2E8F0", tickfont=dict(color="#1E293B"), title_font=dict(color="#0F172A")),
        yaxis2=dict(title="Cumulative %", overlaying="y", side="right", range=[0, 108], showgrid=False, tickfont=dict(color="#1E293B"), title_font=dict(color="#0F172A")),
        xaxis=dict(tickangle=-15),
    )
    return apply_clean_layout(fig, title, height=400)


def plot_gantt(schedule_df: pd.DataFrame) -> go.Figure:
    if schedule_df.empty:
        return go.Figure()
    df = schedule_df.copy()
    df["start"] = pd.to_datetime(df["start"])
    df["end"] = pd.to_datetime(df["end"])
    fig = px.timeline(
        df,
        x_start="start",
        x_end="end",
        y="task",
        color="status",
        hover_data=["owner", "dependency", "progress"],
        color_discrete_map={
            "Completed": TEAL,
            "In Progress": BLUE,
            "Scheduled": SLATE,
            "Delayed": RED,
        },
    )
    fig.update_yaxes(autorange="reversed", title="")
    fig.update_xaxes(title="Timeline")
    return apply_clean_layout(fig, "Project Schedule & Milestone Gantt Chart", height=360)


def plot_vsm_bars(steps_df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Bar(x=steps_df["Step"], y=steps_df["Value_Added_Min"], name="Value-Added (min)", marker_color=TEAL))
    fig.add_trace(go.Bar(x=steps_df["Step"], y=steps_df["Non_Value_Added_Min"], name="Non-Value-Added / Wait (min)", marker_color=AMBER))
    fig.update_layout(barmode="stack")
    fig.update_yaxes(title="Minutes per Batch")
    return apply_clean_layout(fig, "Value Stream Lead Time Breakdown", height=360)
