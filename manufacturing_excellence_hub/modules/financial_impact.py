"""
Module 6: Results, Financial Impact & Scenario Simulator
Distinguishes modeled/forecast projections from pilot-validated and verified realized savings,
displays live step-by-step equation derivations, and exports Markdown & CSV reports.
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from utils.calculations import simulate_improvement_scenario
from utils.charts import apply_clean_layout
from utils.exports import generate_project_closure_markdown, export_portfolio_csv, export_telemetry_summary_csv
from utils.methodology_guide import render_beginner_banner


def render_financial_impact(
    projects_df: pd.DataFrame,
    telemetry_df: pd.DataFrame,
    risks_df: pd.DataFrame,
    schedule_df: pd.DataFrame,
):
    st.markdown('<div class="section-header">Financial Impact Verification & Business Case Simulator</div>', unsafe_allow_html=True)
    render_beginner_banner(
        title="6. Results, Financial Impact & What-If Scenario Simulator",
        what_it_is="The business scorecard proving whether engineering improvements actually pay off in dollars—plus an interactive 'What-If' calculator to test how cutting downtime or scrap boosts yearly profit.",
        why_it_matters="Companies never count 'hoped-for' savings as real profit. Separating Modeled Forecast (early estimate), Pilot-Validated (trial run), and Verified Realized (audited P&L savings) builds executive trust, while ROI and Payback Period show how fast a project pays for itself.",
        key_terms="ROI (Return on Investment = ((Annual Savings - Project Cost) ÷ Project Cost) × 100) • Payback Period (months required for monthly savings to pay back upfront project cost) • P&L (Profit & Loss income statement) • Contribution Margin (profit earned on each extra good unit produced)"
    )

    st.info(
        "**Governance & Benefit Classification Notice:** All financial figures explicitly separate "
        "*Modeled Forecast* (engineering business case), *Pilot-Validated Run-Rate* (short-term trial measurements), "
        "and *Verified Realized Savings* (finance-approved P&L impact). Synthetic records are used for portfolio demonstration."
    )

    tab_port, tab_sim, tab_rep = st.tabs([
        "Portfolio Benefits & Realization Tracking",
        "Interactive Improvement Scenario Simulator",
        "Management Closure Report & Exports",
    ])

    # Tab 1: Portfolio Financial Comparison
    with tab_port:
        tot_budget = projects_df["planned_budget"].sum()
        tot_spend = projects_df["actual_spend"].sum()
        tot_fcst = projects_df["annualized_savings_forecast"].sum()
        tot_pilot = projects_df["annualized_savings_pilot"].sum()
        tot_real = projects_df["annualized_savings_realized"].sum()
        port_roi = ((tot_fcst - tot_budget) / tot_budget * 100) if tot_budget > 0 else 0.0

        k1, k2, k3 = st.columns(3)
        k1.metric("Total Planned Investment", f"${tot_budget:,.0f}", f"Actual Spend: ${tot_spend:,.0f}", help="Sum of planned_budget across all CI projects.", border=True)
        k2.metric("Modeled Forecast Savings", f"${tot_fcst:,.0f}/yr", "Business case baseline", help="Sum of annualized_savings_forecast estimated during Define/Measure.", border=True)
        k3.metric("Pilot-Validated Run-Rate", f"${tot_pilot:,.0f}/yr", "Trial-measured impact", help="Annualized run-rate extrapolated from controlled pilot shifts.", border=True)

        k4, k5 = st.columns(2)
        k4.metric("Verified Realized Savings", f"${tot_real:,.0f}/yr", "Booked operational impact", help="Audited savings confirmed in Control phase P&L tracking.", border=True)
        k5.metric("Portfolio Modeled ROI", f"{port_roi:.1f}%", "((Forecast - Budget) / Budget) × 100", help="First-year modeled Return on Investment across the portfolio.", border=True)

        fig = go.Figure()
        fig.add_trace(go.Bar(x=projects_df["project_id"], y=projects_df["annualized_savings_forecast"], name="Modeled Forecast ($/yr)", marker_color="#94A3B8"))
        fig.add_trace(go.Bar(x=projects_df["project_id"], y=projects_df["annualized_savings_pilot"], name="Pilot-Validated ($/yr)", marker_color="#1D4ED8"))
        fig.add_trace(go.Bar(x=projects_df["project_id"], y=projects_df["annualized_savings_realized"], name="Verified Realized ($/yr)", marker_color="#0D9488"))
        fig.update_layout(barmode="group")
        fig.update_yaxes(title="Annualized Financial Benefit ($)")
        st.plotly_chart(apply_clean_layout(fig, "Benefit Realization by Project (Forecast vs. Pilot vs. Realized)", height=360), use_container_width=True, theme=None)

        fin_table = projects_df[[
            "project_id", "name", "dmaic_stage", "status",
            "planned_budget", "actual_spend",
            "annualized_savings_forecast", "annualized_savings_pilot", "annualized_savings_realized"
        ]].copy()
        fin_table["Modeled_ROI_%"] = ((fin_table["annualized_savings_forecast"] - fin_table["planned_budget"]) / fin_table["planned_budget"] * 100).round(1)
        fin_table["Payback_Months"] = (fin_table["planned_budget"] / (fin_table["annualized_savings_forecast"] / 12.0)).round(1)
        st.dataframe(
            fin_table,
            use_container_width=True,
            hide_index=True,
            column_config={
                "project_id": st.column_config.TextColumn("Project ID", width="small"),
                "name": st.column_config.TextColumn("Initiative Name", width="large"),
                "dmaic_stage": st.column_config.TextColumn("DMAIC Stage", width="small"),
                "status": st.column_config.TextColumn("Status", width="small"),
                "planned_budget": st.column_config.NumberColumn("Planned Budget", format="$%,.0f"),
                "actual_spend": st.column_config.NumberColumn("Actual Spend", format="$%,.0f"),
                "annualized_savings_forecast": st.column_config.NumberColumn("Forecast Savings/yr", format="$%,.0f"),
                "annualized_savings_pilot": st.column_config.NumberColumn("Pilot Savings/yr", format="$%,.0f"),
                "annualized_savings_realized": st.column_config.NumberColumn("Realized Savings/yr", format="$%,.0f"),
                "Modeled_ROI_%": st.column_config.NumberColumn("Modeled ROI", format="%.1f%%"),
                "Payback_Months": st.column_config.NumberColumn("Payback (Mo)", format="%.1f"),
            },
        )

    # Tab 2: Interactive Scenario Simulator
    with tab_sim:
        st.markdown("**Illustrative Scenario Simulator — Transparent Modeled Operational & Financial Outcome**")
        s_left, s_right = st.columns([1.15, 1.25])

        with s_left:
            st.markdown("*1. Baseline Line Operating Parameters*")
            c1, c2 = st.columns(2)
            cur_unplanned_dt = c1.slider("Current Unplanned Downtime (hrs/day)", 0.2, 5.0, 2.35, 0.05, help="Baseline daily breakdown hours per 16-hr operating day.")
            cur_co_dt = c2.slider("Current Changeover Time (hrs/day)", 0.2, 4.0, 1.65, 0.05, help="Baseline daily die/fixture setup hours per operating day.")
            c3, c4 = st.columns(2)
            cur_rate = c3.number_input("Ideal Line Rate (units/hr)", 20.0, 500.0, 140.0, 5.0, help="Nameplate cycle output per operating hour.")
            cur_scrap = c4.slider("Current Scrap Rate (%)", 0.5, 12.0, 5.4, 0.1, help="Baseline percentage of total produced units rejected as scrap.")
            c5, c6 = st.columns(2)
            op_days = c5.number_input("Operating Days / Year", 180, 365, 250, 5, help="Scheduled plant production days per year.")
            proj_cost = c6.number_input("Estimated Project Cost ($)", 5000.0, 250000.0, 48000.0, 2000.0, help="Total capital, tooling, and engineering implementation cost.")

            st.markdown("*2. Improvement Countermeasure Targets*")
            t1, t2 = st.columns(2)
            red_dt = t1.slider("Target Unplanned DT Reduction (%)", 0, 80, 40, 5, help="Expected percentage reduction in unplanned breakdown hours.")
            red_co = t2.slider("Target Changeover Reduction (%)", 0, 80, 45, 5, help="Expected percentage reduction in setup time via SMED.")
            t3, t4 = st.columns(2)
            red_scrap = t3.slider("Target Scrap Reduction (%)", 0, 80, 48, 2, help="Expected relative percentage reduction in scrap defect rate.")
            labor_saved = t4.slider("Direct Labor Saved (hrs/day)", 0.0, 16.0, 2.0, 0.5, help="Direct operator hours reallocated or saved per operating day.")

            u1, u2, u3 = st.columns(3)
            unit_margin = u1.number_input("Unit Contribution ($)", 1.0, 200.0, 6.50, 0.50, help="Contribution margin earned per incremental good unit shipped.")
            unit_scrap_cost = u2.number_input("Unit Scrap Cost ($)", 1.0, 200.0, 18.75, 0.50, help="Standard manufacturing cost lost per scrapped unit.")
            labor_rate = u3.number_input("Loaded Labor Rate ($/hr)", 15.0, 120.0, 34.0, 1.0, help="Fully burdened hourly shop-floor labor rate.")

        sim = simulate_improvement_scenario(
            current_unplanned_dt_hrs_day=cur_unplanned_dt,
            current_changeover_hrs_day=cur_co_dt,
            current_rate_units_hr=cur_rate,
            current_scrap_pct=cur_scrap,
            target_dt_reduction_pct=red_dt,
            target_co_reduction_pct=red_co,
            target_scrap_reduction_pct=red_scrap,
            labor_hours_saved_day=labor_saved,
            labor_rate_hr=labor_rate,
            unit_contribution_margin=unit_margin,
            unit_scrap_cost=unit_scrap_cost,
            project_cost=proj_cost,
            operating_days_yr=op_days,
        )

        with s_right:
            r1, r2 = st.columns(2)
            r1.metric("Modeled Annual Benefit", f"${sim['annualized_benefit']:,.0f}/yr", f"${sim['monthly_benefit']:,.0f}/mo", help="Capacity Benefit + Scrap Savings + Labor Savings", border=True)
            r2.metric("Hours Recovered", f"{sim['annual_hrs_recovered']:,.1f} hrs/yr", f"+{sim['capacity_gain_pct']}% net capacity", help="((DT × DT_Red%) + (CO × CO_Red%)) × Operating_Days", border=True)

            r3, r4 = st.columns(2)
            r3.metric("Additional Good Units", f"{sim['additional_units']:,}/yr", f"+{sim['scrap_units_saved']:,} scrap avoided", help="Recovered_Hours × Ideal_Line_Rate", border=True)
            r4.metric("Modeled ROI & Payback", f"{sim['roi_pct']:.1f}% ROI", f"Payback: {sim['payback_months']:.1f} months", help="First-year return on project investment and payback horizon.", border=True)

            fig_sim = go.Figure(
                go.Bar(
                    x=["Capacity Uptime Gain", "Scrap Reduction Savings", "Direct Labor Savings"],
                    y=[sim["capacity_benefit"], sim["scrap_benefit"], sim["labor_benefit"]],
                    marker_color=["#0F2942", "#0D9488", "#1D4ED8"],
                    text=[f"${sim['capacity_benefit']:,.0f}", f"${sim['scrap_benefit']:,.0f}", f"${sim['labor_benefit']:,.0f}"],
                    textposition="auto",
                )
            )
            fig_sim.update_yaxes(title="Annualized Modeled Benefit ($)")
            st.plotly_chart(apply_clean_layout(fig_sim, "Modeled Annualized Benefit Breakdown", height=300), use_container_width=True, theme=None)

            dt_rec_day = cur_unplanned_dt * (red_dt / 100.0)
            co_rec_day = cur_co_dt * (red_co / 100.0)
            with st.expander("Live Step-by-Step Calculation Audit Trail", expanded=True):
                st.markdown(
                    f"""
                    1. **Daily Uptime Recovered:** `({cur_unplanned_dt:.2f} hrs × {red_dt}%) + ({cur_co_dt:.2f} hrs × {red_co}%)` = **{dt_rec_day + co_rec_day:.3f} hrs/day**
                    2. **Annual Hours Recovered:** `{dt_rec_day + co_rec_day:.3f} hrs/day × {op_days} days` = **{sim['annual_hrs_recovered']:,.1f} hrs/yr**
                    3. **Capacity Uptime Benefit:** `{sim['annual_hrs_recovered']:,.1f} hrs × {cur_rate:.0f} units/hr × ${unit_margin:.2f}/unit` = **${sim['capacity_benefit']:,.0f}/yr**
                    4. **Scrap Reduction Savings:** `{sim['scrap_units_saved']:,} avoided scrap units × ${unit_scrap_cost:.2f}/unit` = **${sim['scrap_benefit']:,.0f}/yr**
                    5. **Direct Labor Savings:** `{labor_saved:.1f} hrs/day × ${labor_rate:.2f}/hr × {op_days} days` = **${sim['labor_benefit']:,.0f}/yr**
                    6. **Total Annualized Benefit:** `${sim['capacity_benefit']:,.0f} + ${sim['scrap_benefit']:,.0f} + ${sim['labor_benefit']:,.0f}` = **${sim['annualized_benefit']:,.0f}/yr** (`${sim['monthly_benefit']:,.0f}/mo`)
                    7. **ROI & Payback:** `(${sim['annualized_benefit']:,.0f} - ${proj_cost:,.0f}) / ${proj_cost:,.0f}` = **{sim['roi_pct']:.1f}% ROI** | `${proj_cost:,.0f} / ${sim['monthly_benefit']:,.0f}` = **{sim['payback_months']:.1f} months**
                    """
                )

    # Tab 3: Export & Closure Reports (Pure Markdown & CSV — pure standard library and pandas)
    with tab_rep:
        proj_map = {f"{r['project_id']} — {r['name']}": r["project_id"] for _, r in projects_df.iterrows()}
        sel_p = st.selectbox("Select Project for Management Closure Summary", list(proj_map.keys()), key="rep_proj_sel")
        pid = proj_map[sel_p]
        proj_dict = projects_df[projects_df["project_id"] == pid].iloc[0].to_dict()

        md_report = generate_project_closure_markdown(
            proj_dict,
            risks_df[risks_df["project_id"] == pid],
            schedule_df[schedule_df["project_id"] == pid],
        )

        e1, e2, e3 = st.columns(3)
        e1.download_button(
            label="Download Project Closure Report (.md)",
            data=md_report,
            file_name=f"{pid}_Executive_Closure_Report.md",
            mime="text/markdown",
            use_container_width=True,
        )
        e2.download_button(
            label="Download CI Projects Portfolio (.csv)",
            data=export_portfolio_csv(projects_df),
            file_name="Manufacturing_Excellence_CI_Portfolio.csv",
            mime="text/csv",
            use_container_width=True,
        )
        e3.download_button(
            label="Download Line KPI Summary (.csv)",
            data=export_telemetry_summary_csv(telemetry_df),
            file_name="Manufacturing_Line_KPI_Summary.csv",
            mime="text/csv",
            use_container_width=True,
        )

        st.markdown("### Report Preview")
        st.markdown(md_report)
