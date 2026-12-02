"""
Module 3: Project Management Workspace (PMI / PMBOK)
Charter, Schedule/Gantt, Stakeholder Register, Risk Matrix, Resource Allocation, and Budget Control.
"""
import streamlit as st
import pandas as pd
from utils.database import upsert_project, insert_row
from utils.charts import plot_gantt
from utils.methodology_guide import render_beginner_banner


def render_project_management(
    projects_df: pd.DataFrame,
    schedule_df: pd.DataFrame,
    risks_df: pd.DataFrame,
    stakeholders_df: pd.DataFrame,
):
    st.markdown('<div class="section-header">Enterprise Project Management Workspace — PMBOK (Project Management Body of Knowledge)</div>', unsafe_allow_html=True)
    render_beginner_banner(
        title="3. Project Management Workspace (PMI / PMBOK)",
        what_it_is="The command center for keeping an engineering project on schedule, on budget, and aligned with leadership—covering the Project Charter, Gantt timeline, Risk Register, Stakeholders, and Budget.",
        why_it_matters="Even a brilliant engineering fix fails if parts arrive late, budgets overrun, or plant supervisors aren't trained on the change. Scoring Risks (Probability × Impact) prevents surprises before they happen.",
        key_terms="PMI / PMBOK (Project Management Institute / Project Management Body of Knowledge) • WBS (Work Breakdown Structure: breaking big goals into scheduled milestones) • Gantt Chart (visual timeline bar chart showing task start/end dates & dependencies) • Risk Score (Probability 1–5 × Impact 1–5; >=15 is Critical)"
    )

    proj_map = {f"{r['project_id']} — {r['name']}": r["project_id"] for _, r in projects_df.iterrows()}
    sel_label = st.selectbox("Active Project Portfolio Selection", list(proj_map.keys()), key="pm_proj_select")
    pid = proj_map[sel_label]
    proj = projects_df[projects_df["project_id"] == pid].iloc[0].to_dict()

    # PMBOK Process Group indicator
    phases = ["Initiating", "Planning", "Executing", "Monitoring & Controlling", "Closing"]
    curr_p = proj["pm_phase"] if proj["pm_phase"] in phases else "Executing"
    p_cols = st.columns(5)
    for idx, ph in enumerate(phases):
        active = ph == curr_p
        p_cols[idx].markdown(
            f"<div style='padding:0.45rem; border-radius:5px; text-align:center; font-size:0.82rem; font-weight:600; "
            f"background:{'#DBEAFE' if active else '#F8FAFC'}; color:{'#0F2942' if active else '#475569'}; border:1px solid #CBD5E1;'>"
            f"{ph}</div>",
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)

    t_charter, t_sched, t_risk, t_stake, t_res_bud = st.tabs([
        "Project Charter",
        "Schedule & Gantt",
        "Risk Register",
        "Stakeholder Register",
        "Resources & Budget",
    ])

    # 1. Charter
    with t_charter:
        with st.form("pm_charter_form"):
            c1, c2, c3 = st.columns(3)
            pm_phase = c1.selectbox("PMBOK Process Group", phases, index=phases.index(curr_p))
            start_dt = c2.text_input("Start Date", value=proj["start_date"])
            target_dt = c3.text_input("Target Completion Date", value=proj["target_date"])

            deliverables = st.text_area("Key Deliverables", value=proj["deliverables"], height=80)
            success_crit = st.text_area("Success & Acceptance Criteria", value=proj["success_criteria"], height=70)
            ca, cb = st.columns(2)
            constraints = ca.text_area("Constraints", value=proj["constraints"], height=70)
            assumptions = cb.text_area("Assumptions", value=proj["assumptions"], height=70)

            if st.form_submit_button("Update Project Charter"):
                proj.update({
                    "pm_phase": pm_phase,
                    "start_date": start_dt,
                    "target_date": target_dt,
                    "deliverables": deliverables,
                    "success_criteria": success_crit,
                    "constraints": constraints,
                    "assumptions": assumptions,
                })
                upsert_project(proj)
                st.success("Project charter updated.")
                st.rerun()

    # 2. Schedule & Gantt
    with t_sched:
        p_sched = schedule_df[schedule_df["project_id"] == pid].copy()
        if not p_sched.empty:
            st.plotly_chart(plot_gantt(p_sched), use_container_width=True, theme=None)
            st.dataframe(p_sched[["milestone_id", "task", "owner", "start", "end", "dependency", "progress", "status"]], use_container_width=True, hide_index=True)
        else:
            st.info("No milestones logged for this project yet.")

        with st.expander("+ Add Schedule Milestone / Work Package"):
            with st.form("add_ms_form"):
                m1, m2, m3 = st.columns(3)
                ms_id = m1.text_input("Milestone ID", value=f"MS-{len(schedule_df)+1:02d}")
                ms_task = m2.text_input("Work Package / Milestone")
                ms_owner = m3.text_input("Owner", value="J. Miller")
                m4, m5, m6, m7 = st.columns(4)
                ms_start = m4.text_input("Start (YYYY-MM-DD)", value="2026-12-01")
                ms_end = m5.text_input("End (YYYY-MM-DD)", value="2026-12-14")
                ms_dep = m6.text_input("Predecessor", value="None")
                ms_status = m7.selectbox("Status", ["Scheduled", "In Progress", "Completed", "Delayed"])
                ms_prog = st.slider("Completion %", 0, 100, 0)
                if st.form_submit_button("Add Milestone") and ms_task.strip():
                    insert_row("schedule", {
                        "milestone_id": ms_id, "project_id": pid, "task": ms_task.strip(),
                        "owner": ms_owner, "start": ms_start, "end": ms_end,
                        "dependency": ms_dep, "progress": ms_prog, "status": ms_status,
                    })
                    st.success("Milestone added.")
                    st.rerun()

    # 3. Risk Register
    with t_risk:
        p_risks = risks_df[risks_df["project_id"] == pid].copy()
        if not p_risks.empty:
            p_risks["risk_score"] = p_risks["probability"] * p_risks["impact"]
            p_risks["severity"] = p_risks["risk_score"].apply(
                lambda s: "Critical (>=15)" if s >= 15 else ("Moderate (8-14)" if s >= 8 else "Low (<8)")
            )
            st.dataframe(
                p_risks[["risk_id", "description", "probability", "impact", "risk_score", "severity", "mitigation", "owner", "status"]],
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("No active risks logged for this project.")

        with st.expander("+ Log New Project Risk"):
            with st.form("add_risk_form"):
                r1, r2 = st.columns([2, 1])
                r_desc = r1.text_input("Risk Description")
                r_owner = r2.text_input("Risk Owner", value="J. Miller")
                r3, r4, r5 = st.columns(3)
                r_prob = r3.slider("Probability (1-5)", 1, 5, 3)
                r_imp = r4.slider("Impact (1-5)", 1, 5, 3)
                r_stat = r5.selectbox("Status", ["Open", "Mitigated", "Accepted", "Closed"])
                r_mit = st.text_input("Mitigation / Contingency Plan")
                if st.form_submit_button("Add Risk") and r_desc.strip():
                    insert_row("risks", {
                        "risk_id": f"RSK-{len(risks_df)+1:02d}",
                        "project_id": pid,
                        "description": r_desc.strip(),
                        "probability": r_prob,
                        "impact": r_imp,
                        "mitigation": r_mit,
                        "owner": r_owner,
                        "status": r_stat,
                    })
                    st.success("Risk added to register.")
                    st.rerun()

    # 4. Stakeholder Register
    with t_stake:
        p_stake = stakeholders_df[stakeholders_df["project_id"] == pid].copy()
        if not p_stake.empty:
            st.dataframe(p_stake[["stakeholder_id", "name", "role", "responsibility", "influence", "interest", "communication"]], use_container_width=True, hide_index=True)
        with st.expander("+ Add Stakeholder"):
            with st.form("add_stake_form"):
                s1, s2 = st.columns(2)
                s_name = s1.text_input("Stakeholder Name")
                s_role = s2.text_input("Title / Role")
                s_resp = st.text_input("Project Responsibility")
                s3, s4, s5 = st.columns(3)
                s_inf = s3.selectbox("Influence", ["High", "Medium", "Low"])
                s_int = s4.selectbox("Interest", ["High", "Medium", "Low"])
                s_comm = s5.text_input("Communication Cadence", value="Weekly Status Brief")
                if st.form_submit_button("Save Stakeholder") and s_name.strip():
                    insert_row("stakeholders", {
                        "stakeholder_id": f"STK-{len(stakeholders_df)+1:02d}",
                        "project_id": pid, "name": s_name.strip(), "role": s_role,
                        "responsibility": s_resp, "influence": s_inf, "interest": s_int, "communication": s_comm,
                    })
                    st.success("Stakeholder added.")
                    st.rerun()

    # 5. Resources & Budget
    with t_res_bud:
        b1, b2, b3, b4 = st.columns(4)
        variance = proj["planned_budget"] - proj["forecast_spend"]
        b1.metric("Planned Budget", f"${proj['planned_budget']:,.0f}")
        b2.metric("Actual Expenditure", f"${proj['actual_spend']:,.0f}")
        b3.metric("Forecast at Completion", f"${proj['forecast_spend']:,.0f}", delta=f"${variance:,.0f} vs Plan")
        b4.metric("Modeled Annual Return", f"${proj['annualized_savings_forecast']:,.0f}")

        st.markdown("**Resource Allocation Matrix (Illustrative Engineering & Shop-Floor Capacity)**")
        res_data = pd.DataFrame([
            {"Resource": "J. Miller (CI Lead / Black Belt)", "Type": "Personnel", "Allocated_Hrs": 64, "Available_Hrs": 80, "Utilization": "80%"},
            {"Resource": "K. Brooks (Controls & Tooling Tech)", "Type": "Personnel", "Allocated_Hrs": 48, "Available_Hrs": 60, "Utilization": "80%"},
            {"Resource": "M. Torres (Area Production Supervisor)", "Type": "Personnel", "Allocated_Hrs": 24, "Available_Hrs": 40, "Utilization": "60%"},
            {"Resource": "Weekend Maintenance Window (Press 201-204)", "Type": "Equipment", "Allocated_Hrs": 16, "Available_Hrs": 24, "Utilization": "67%"},
        ])
        st.dataframe(res_data, use_container_width=True, hide_index=True)

        with st.form("budget_update_form"):
            u1, u2, u3 = st.columns(3)
            new_plan = u1.number_input("Planned Budget ($)", value=float(proj["planned_budget"]), step=1000.0)
            new_act = u2.number_input("Actual Spend ($)", value=float(proj["actual_spend"]), step=500.0)
            new_fcst = u3.number_input("Forecast Total Spend ($)", value=float(proj["forecast_spend"]), step=500.0)
            if st.form_submit_button("Save Budget Figures"):
                proj.update({"planned_budget": new_plan, "actual_spend": new_act, "forecast_spend": new_fcst})
                upsert_project(proj)
                st.success("Budget updated.")
                st.rerun()
