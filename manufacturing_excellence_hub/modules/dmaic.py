"""
Module 2: DMAIC Project Manager
Structured Six Sigma lifecycle across Define, Measure, Analyze, Improve, and Control.
"""
import streamlit as st
import pandas as pd
from utils.database import upsert_project
from utils.methodology_guide import render_beginner_banner

DMAIC_STAGES = ["Define", "Measure", "Analyze", "Improve", "Control"]


def render_dmaic(projects_df: pd.DataFrame):
    st.markdown('<div class="section-header">Six Sigma DMAIC (Define, Measure, Analyze, Improve, Control) Lifecycle</div>', unsafe_allow_html=True)
    render_beginner_banner(
        title="2. Six Sigma DMAIC Project Manager",
        what_it_is="A structured 5-step scientific method for fixing factory problems: Define the problem, Measure baseline numbers, Analyze root causes, Improve the process with pilot fixes, and Control it so the problem never returns.",
        why_it_matters="Without DMAIC gate reviews, teams jump straight to expensive 'fixes' that don't solve the real root cause—or the improvement fades away 2 weeks later when operators revert to old habits.",
        key_terms="DMAIC (Define, Measure, Analyze, Improve, Control) • Six Sigma (data-driven method to eliminate defects) • CTQ (Critical-to-Quality: exact specs the customer cares about) • MSA (Measurement System Analysis: proving gauges are accurate) • SOP (Standard Operating Procedure: step-by-step operator instructions) • SPC (Statistical Process Control: live charts catching drift early)"
    )

    col_sel, col_new = st.columns([2.2, 1.0])
    project_options = {f"{r['project_id']} — {r['name']}": r["project_id"] for _, r in projects_df.iterrows()}
    selected_label = col_sel.selectbox("Select Improvement Project", list(project_options.keys()))
    sel_pid = project_options[selected_label]
    proj = projects_df[projects_df["project_id"] == sel_pid].iloc[0].to_dict()

    with col_new.expander("+ Create New DMAIC Project"):
        with st.form("new_dmaic_proj_form"):
            new_id = st.text_input("Project ID", value=f"CI-2026-0{len(projects_df)+1}")
            new_name = st.text_input("Project Title", placeholder="e.g., Line A Setup Time Reduction")
            new_line = st.selectbox("Production Line", [
                "Line A — CNC Machining Cell",
                "Line B — Automated Stamping & Press",
                "Line C — Robotic Weld & Final Assembly",
            ])
            new_sponsor = st.text_input("Sponsor", value="E. Vance (VP Operations)")
            new_owner = st.text_input("Project Owner", value="J. Miller (CI Lead)")
            new_prob = st.text_area("Problem Statement")
            new_obj = st.text_area("Objective")
            new_savings = st.number_input("Modeled Annualized Savings ($)", min_value=0.0, value=75000.0, step=5000.0)
            submitted = st.form_submit_button("Initialize DMAIC Project")
            if submitted and new_name.strip():
                record = {
                    "project_id": new_id.strip(),
                    "name": new_name.strip(),
                    "line": new_line,
                    "sponsor": new_sponsor,
                    "owner": new_owner,
                    "dmaic_stage": "Define",
                    "pm_phase": "Initiating",
                    "status": "On Track",
                    "start_date": "2026-11-30",
                    "target_date": "2027-03-15",
                    "planned_budget": 25000.0,
                    "actual_spend": 0.0,
                    "forecast_spend": 25000.0,
                    "annualized_savings_forecast": new_savings,
                    "annualized_savings_pilot": 0.0,
                    "annualized_savings_realized": 0.0,
                    "problem_statement": new_prob or "Pending baseline characterization.",
                    "business_case": "Reduce operational waste and recover line capacity.",
                    "objective": new_obj or "Achieve target KPI improvement within 90 days.",
                    "scope": "In Scope: Primary work center. Out of Scope: Upstream suppliers.",
                    "deliverables": "Standard work, root cause report, control plan.",
                    "success_criteria": "30-day sustained KPI target attainment.",
                    "constraints": "Zero unplanned customer delivery impact.",
                    "assumptions": "Engineering and maintenance support available.",
                    "ctq_requirements": "Cycle time & first-pass yield within specification.",
                    "baseline_metric": "TBD during Measure gate",
                    "target_metric": "TBD during Measure gate",
                    "data_collection_plan": "30-shift automated PLC and operator log sampling.",
                    "root_causes": "Pending Analyze phase verification.",
                    "countermeasures": "Pending Improve phase pilot.",
                    "pilot_results": "Not yet executed.",
                    "control_plan": "SPC monitoring + Tier-1 shift audit.",
                    "kpi_owner": "Area Production Supervisor",
                    "monitoring_freq": "Per Shift",
                    "operating_ranges": "Within +/- 3 sigma control limits",
                    "escalation_triggers": "2 consecutive out-of-spec batches",
                    "sop_ref": "SOP-CI-DRAFT",
                }
                upsert_project(record)
                st.success(f"Created project {new_id}.")
                st.rerun()

    # Visual DMAIC Stage Chevron / Progress Bar
    curr_idx = DMAIC_STAGES.index(proj["dmaic_stage"]) if proj["dmaic_stage"] in DMAIC_STAGES else 0
    stage_cols = st.columns(5)
    for idx, stg in enumerate(DMAIC_STAGES):
        if idx < curr_idx:
            bg, fg, icon = "#DCFCE7", "#15803D", "COMPLETED"
        elif idx == curr_idx:
            bg, fg, icon = "#DBEAFE", "#1E3A8A", "ACTIVE GATE"
        else:
            bg, fg, icon = "#F1F5F9", "#64748B", "UPCOMING"
        stage_cols[idx].markdown(
            f"""
            <div style="background:{bg}; color:{fg}; padding:0.6rem; border-radius:6px; text-align:center; border:1px solid #CBD5E1;">
                <div style="font-weight:700; font-size:0.95rem;">{idx+1}. {stg.upper()}</div>
                <div style="font-size:0.72rem; opacity:0.9;">{icon}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:0.8rem;'></div>", unsafe_allow_html=True)

    # Gate advancement & editing form
    with st.form("dmaic_edit_form"):
        g1, g2, g3 = st.columns(3)
        new_stage = g1.selectbox("Current DMAIC Gate", DMAIC_STAGES, index=curr_idx)
        new_status = g2.selectbox("Project Health Status", ["On Track", "At Risk", "Delayed", "Completed"], index=["On Track", "At Risk", "Delayed", "Completed"].index(proj["status"]) if proj["status"] in ["On Track", "At Risk", "Delayed", "Completed"] else 0)
        g3.text_input("Assigned Production Line", value=proj["line"], disabled=True)

        tab_d, tab_m, tab_a, tab_i, tab_c = st.tabs([
            "1. Define", "2. Measure", "3. Analyze", "4. Improve", "5. Control"
        ])

        with tab_d:
            d1, d2 = st.columns(2)
            sponsor = d1.text_input("Project Sponsor", value=proj["sponsor"])
            owner = d2.text_input("Project Lead / Belt", value=proj["owner"])
            prob = st.text_area("Problem Statement", value=proj["problem_statement"], height=80)
            bcase = st.text_area("Business Case & Expected Benefits", value=proj["business_case"], height=75)
            obj = st.text_area("Project Objective (SMART)", value=proj["objective"], height=70)
            c_sc, c_ctq = st.columns(2)
            scope = c_sc.text_area("Scope & Exclusions", value=proj["scope"], height=75)
            ctq = c_ctq.text_area("Critical-to-Quality (CTQ) Requirements", value=proj["ctq_requirements"], height=75)

        with tab_m:
            m1, m2 = st.columns(2)
            baseline_m = m1.text_input("Baseline Performance Metrics", value=proj["baseline_metric"])
            target_m = m2.text_input("Target Performance Metrics", value=proj["target_metric"])
            dc_plan = st.text_area("Data Collection Plan & Measurement System Analysis (MSA)", value=proj["data_collection_plan"], height=95)

        with tab_a:
            root_causes = st.text_area("Validated Root Causes & Hypothesis Testing Evidence", value=proj["root_causes"], height=110)
            st.info("Tip: Use Module 5 (Root Cause & Process Analysis) to run Pareto, 5 Whys, Fishbone, and Value Stream analyses and link findings here.")

        with tab_i:
            countermeasures = st.text_area("Selected Countermeasures & Engineering Actions", value=proj["countermeasures"], height=95)
            pilot_res = st.text_area("Pilot Validation Results & Capability Shift", value=proj["pilot_results"], height=95)

        with tab_c:
            c1, c2 = st.columns(2)
            kpi_owner = c1.text_input("Process / KPI Owner", value=proj["kpi_owner"])
            mon_freq = c2.text_input("Monitoring Frequency", value=proj["monitoring_freq"])
            c3, c4 = st.columns(2)
            op_range = c3.text_input("Acceptable Operating Ranges", value=proj["operating_ranges"])
            sop_ref = c4.text_input("Standard Operating Procedure (SOP)", value=proj["sop_ref"])
            esc_trig = st.text_area("Out-of-Control Escalation Triggers", value=proj["escalation_triggers"], height=70)
            ctrl_plan = st.text_area("Control Plan & Sustain Governance", value=proj["control_plan"], height=80)

        if st.form_submit_button("Save DMAIC Record & Update Gate"):
            proj.update({
                "dmaic_stage": new_stage,
                "status": new_status,
                "sponsor": sponsor,
                "owner": owner,
                "problem_statement": prob,
                "business_case": bcase,
                "objective": obj,
                "scope": scope,
                "ctq_requirements": ctq,
                "baseline_metric": baseline_m,
                "target_metric": target_m,
                "data_collection_plan": dc_plan,
                "root_causes": root_causes,
                "countermeasures": countermeasures,
                "pilot_results": pilot_res,
                "kpi_owner": kpi_owner,
                "monitoring_freq": mon_freq,
                "operating_ranges": op_range,
                "sop_ref": sop_ref,
                "escalation_triggers": esc_trig,
                "control_plan": ctrl_plan,
            })
            upsert_project(proj)
            st.success("DMAIC project record saved to database.")
            st.rerun()
