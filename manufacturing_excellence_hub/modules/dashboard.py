"""
Module 1: Continuous Improvement Dashboard
Uses native Streamlit st.metric(border=True, help=...) for guaranteed readability,
reliable tooltips, and zero text overflow.
"""
import streamlit as st
import pandas as pd
from utils.calculations import compute_dashboard_kpis
from utils.charts import plot_oee_trend, plot_planned_vs_actual, plot_pareto
from utils.methodology_guide import KPI_DEFINITIONS, render_beginner_banner


def render_native_kpi(col, kpi_key: str, value: str, delta: str):
    meta = KPI_DEFINITIONS[kpi_key]
    help_text = f"**Formula:** {meta['formula']}\n\n{meta['tooltip']}\n\n**Data Source:** {meta['source']}"
    col.metric(
        label=meta["label"],
        value=value,
        delta=delta,
        help=help_text,
        border=True,
    )


def render_dashboard(telemetry_df: pd.DataFrame, pareto_df: pd.DataFrame, projects_df: pd.DataFrame):
    st.markdown('<div class="section-header">Operational Performance & Continuous Improvement Overview</div>', unsafe_allow_html=True)
    render_beginner_banner(
        title="1. Continuous Improvement (CI) Dashboard",
        what_it_is="The factory's live health monitor. It tracks how well our three production lines turn paid shift hours into good, sellable parts.",
        why_it_matters="Instead of guessing where money is being lost, engineers use these 10 KPIs (Key Performance Indicators) and Pareto charts to pinpoint the single biggest bottleneck machine costing the company money.",
        key_terms="OEE (Overall Equipment Effectiveness = Availability × Performance × Quality) • FPY (First-Pass Yield: % of parts made right the first time) • COPQ (Cost of Poor Quality: dollars lost to scrap & downtime) • Pareto (80/20 rule: finding the top ~20% of causes creating ~80% of losses) • TOC (Theory of Constraints: fixing the slowest bottleneck step first)"
    )

    # Filter bar
    f1, f2, f3 = st.columns([1.2, 1.4, 1.3])
    facilities = ["All Facilities"] + sorted(telemetry_df["facility"].unique().tolist())
    sel_facility = f1.selectbox(
        "Facility",
        facilities,
        help="Filter telemetry across Plant 1 (Midwest Assembly) and Plant 2 (South Finishing).",
    )

    filtered_df = telemetry_df.copy()
    if sel_facility != "All Facilities":
        filtered_df = filtered_df[filtered_df["facility"] == sel_facility]

    lines = ["All Production Lines"] + sorted(filtered_df["line"].unique().tolist())
    sel_line = f2.selectbox(
        "Production Line",
        lines,
        help="Filter down to an individual work-center line to isolate bottleneck OEE and scrap drivers.",
    )
    if sel_line != "All Production Lines":
        filtered_df = filtered_df[filtered_df["line"] == sel_line]

    min_dt, max_dt = filtered_df["date"].min().date(), filtered_df["date"].max().date()
    date_range = f3.date_input(
        "Date Window (90-Day Telemetry)",
        value=(min_dt, max_dt),
        min_value=min_dt,
        max_value=max_dt,
        help="Select start and end dates from the 90-day daily line-shift telemetry dataset.",
    )
    if isinstance(date_range, tuple) and len(date_range) == 2:
        filtered_df = filtered_df[
            (filtered_df["date"].dt.date >= date_range[0]) & (filtered_df["date"].dt.date <= date_range[1])
        ]

    kpis = compute_dashboard_kpis(filtered_df, projects_df)
    st.caption(
        f"Showing aggregated metrics across **{len(filtered_df)} shift-day records** ({filtered_df['date'].nunique()} operating days). "
        "Hover over the `?` icon on any KPI card for exact mathematical formulas and upstream data sources."
    )

    # Row 1 KPIs: OEE & Components
    c1, c2, c3, c4, c5 = st.columns(5)
    oee_gap = round(kpis["oee"] - 78.0, 1)
    render_native_kpi(c1, "oee", f"{kpis['oee']}%", f"{oee_gap:+.1f}% vs 78.0% Target")
    render_native_kpi(c2, "availability", f"{kpis['availability']}%", "Target: 88.0%")
    render_native_kpi(c3, "performance", f"{kpis['performance']}%", "Target: 92.0%")
    render_native_kpi(c4, "quality", f"{kpis['quality']}%", f"FPY: {kpis['fpy']}%")
    render_native_kpi(c5, "attainment", f"{kpis['attainment']}%", f"{kpis['good_units']:,} / {kpis['planned_units']:,} units")

    # Row 2 KPIs: Losses & CI Pipeline
    c6, c7, c8, c9, c10 = st.columns(5)
    render_native_kpi(c6, "downtime", f"{kpis['downtime_hrs']:,.1f} hrs", f"Avg Changeover: {kpis['changeover_hrs']} min/d")
    render_native_kpi(c7, "scrap_rate", f"{kpis['scrap_rate']}%", "Target: <= 2.50%")
    render_native_kpi(c8, "labor_prod", f"{kpis['labor_prod']} u/hr", "Good units / labor hr")
    render_native_kpi(c9, "inefficiency_cost", f"${kpis['inefficiency_cost']:,.0f}", "Scrap + Downtime burden")
    render_native_kpi(c10, "ci_pipeline", f"{kpis['open_projects']} Projects", f"${kpis['annualized_savings']:,.0f}/yr Modeled")

    # Charts Row
    ch1, ch2 = st.columns(2)
    with ch1:
        st.plotly_chart(plot_oee_trend(filtered_df, target_oee=78.0), use_container_width=True, theme=None)
    with ch2:
        st.plotly_chart(plot_planned_vs_actual(filtered_df), use_container_width=True, theme=None)

    # Pareto & Management Decision Support
    p1, p2 = st.columns([1.15, 1.0])
    with p1:
        pareto_cat = st.radio(
            "Pareto Loss Driver View",
            ["Downtime", "Defects"],
            horizontal=True,
            help="Toggle between downtime fault categories and quality scrap defect modes ranked by financial cost ($).",
        )
        sub_pareto = pareto_df[pareto_df["category"] == pareto_cat]
        if sel_line != "All Production Lines":
            sub_pareto = sub_pareto[sub_pareto["line"] == sel_line]
        if not sub_pareto.empty:
            st.plotly_chart(
                plot_pareto(sub_pareto, "cause", "cost_impact", f"Pareto Analysis: {pareto_cat} Financial Impact ($)", "Cost Impact ($)"),
                use_container_width=True, theme=None,
            )
        else:
            st.info("No Pareto records match the current production line filter.")

    with p2:
        st.markdown('<div class="section-header">Management Action Summary & Bottleneck Diagnosis</div>', unsafe_allow_html=True)
        line_summary = (
            telemetry_df.groupby("line", as_index=False)
            .agg(
                OEE=("oee", "mean"),
                Downtime_Hrs=("total_downtime_hrs", "sum"),
                Scrap_Pct=("scrap_units", lambda s: s.sum() / telemetry_df.loc[s.index, "total_units"].sum() * 100),
                Inefficiency_Cost=("inefficiency_cost", "sum"),
            )
            .sort_values("OEE")
        )
        worst_line = line_summary.iloc[0]
        st.markdown(
            f"""
            - **Goal Attainment:** Overall schedule attainment stands at **{kpis['attainment']}%** ({kpis['good_units']:,} good units vs. {kpis['planned_units']:,} planned).
            - **Primary Constraint (Theory of Constraints):** **{worst_line['line']}** exhibits the lowest OEE (**{worst_line['OEE']:.1f}%**) and highest inefficiency burden (**${worst_line['Inefficiency_Cost']:,.0f}**), driven by die changeover durations and feeder micro-stops.
            - **Top Vital-Few Drivers:** Die & fixture changeover delays ($84,200) and dimensional stamping burrs ($72,000) represent the primary 80/20 Pareto loss levers.
            - **Recommended Priority:** Execute **CI-2026-01 (Line B SMED & Feeder Stabilization)** through Pilot validation and lock in Tier-2 escalation controls.
            """
        )

        disp_df = line_summary.copy()
        disp_df["OEE"] = disp_df["OEE"].map(lambda x: f"{x:.1f}%")
        disp_df["Downtime_Hrs"] = disp_df["Downtime_Hrs"].map(lambda x: f"{x:,.1f} hrs")
        disp_df["Scrap_Pct"] = disp_df["Scrap_Pct"].map(lambda x: f"{x:.2f}%")
        disp_df["Inefficiency_Cost"] = disp_df["Inefficiency_Cost"].map(lambda x: f"${x:,.0f}")
        st.dataframe(disp_df, use_container_width=True, hide_index=True)

    # Explicit Data Lineage & Raw Telemetry Inspector
    with st.expander("Inspect Underlying Shift-Day Telemetry & Calculation Audit Trail"):
        st.markdown(
            """
            **Row-Level Calculation Equations (`data/synthetic_data.py`):**
            - `operating_hrs = planned_hrs - (unplanned_downtime_hrs + changeover_hrs)`
            - `availability = (operating_hrs / planned_hrs) × 100`
            - `total_units = round(operating_hrs × ideal_rate × performance_factor)`
            - `good_units = total_units - scrap_units` | `quality = (good_units / total_units) × 100`
            - `oee = (availability / 100) × (performance / 100) × (quality / 100) × 100`
            - `inefficiency_cost = (scrap_units × unit_cost) + (total_downtime_hrs × ideal_rate × unit_cost × 0.35)`
            """
        )
        st.dataframe(filtered_df.head(25), use_container_width=True, hide_index=True)
