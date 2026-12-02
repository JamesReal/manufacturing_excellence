"""
Module 5: Root Cause & Process Analysis Toolkit
Pareto Analysis, Interactive 5 Whys, Fishbone (Ishikawa), Process & Value Stream Mapping, 8 Wastes, and 5S Audit.
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from utils.charts import plot_pareto, plot_vsm_bars, apply_clean_layout
from utils.database import insert_row
from utils.methodology_guide import render_beginner_banner


def render_root_cause(pareto_df: pd.DataFrame, projects_df: pd.DataFrame):
    st.markdown('<div class="section-header">Lean Six Sigma Root Cause & Process Analysis Toolkit</div>', unsafe_allow_html=True)
    render_beginner_banner(
        title="5. Lean Six Sigma Root Cause & Process Analysis Toolkit",
        what_it_is="Six hands-on detective tools used on the factory floor: Pareto Charts (80/20 rule), 5 Whys drill-down, 6M Fishbone diagrams, Value Stream Mapping (VSM), Lean 8 Wastes (TIMWOODS), and a 5S workplace audit.",
        why_it_matters="If a machine jams and you only restart it, it will jam again tomorrow. These tools separate surface symptoms from the true systemic root cause—and expose hidden waiting time where parts sit idle.",
        key_terms="Pareto (80/20 bar + cumulative % chart) • 5 Whys (asking 'Why?' 5 times to find the root cause) • 6M Fishbone / Ishikawa (grouping causes by People, Machines, Methods, Materials, Measurement, Environment) • VSM (Value Stream Mapping: Value-Added vs. Non-Value-Added wait time) • PCE (Process Cycle Efficiency = Value-Added ÷ Total Lead Time) • TIMWOODS (8 Lean Wastes) • 5S (Sort, Set in Order, Shine, Standardize, Sustain)"
    )

    t_par, t_5w, t_fish, t_vsm, t_waste, t_5s = st.tabs([
        "Pareto Analysis",
        "5 Whys Builder",
        "Fishbone (Ishikawa)",
        "Process & Value Stream Map",
        "8 Wastes (TIMWOODS)",
        "5S Workplace Audit",
    ])

    # 1. Pareto
    with t_par:
        p1, p2 = st.columns(2)
        cat = p1.selectbox("Loss Category", ["Downtime", "Defects"], key="rca_par_cat")
        metric = p2.selectbox("Ranking Metric", ["cost_impact", "hours_or_units", "count"], format_func=lambda x: {"cost_impact": "Financial Cost ($)", "hours_or_units": "Downtime Hours / Scrap Units", "count": "Event Frequency"}[x])
        sub = pareto_df[pareto_df["category"] == cat].copy()
        st.plotly_chart(plot_pareto(sub, "cause", metric, f"80/20 Vital-Few Pareto — {cat}", metric.replace("_", " ").title()), use_container_width=True, theme=None)
        st.dataframe(sub.sort_values(metric, ascending=False), use_container_width=True, hide_index=True)

    # 2. Interactive 5 Whys
    with t_5w:
        st.markdown("**Structured 5 Whys Root Cause Drill-Down**")
        with st.form("five_whys_form"):
            pid = st.selectbox("Link to Project", projects_df["project_id"].tolist(), key="5w_pid")
            problem = st.text_input("Problem Symptom", value="Line B die changeover averages 99 minutes against a 50-minute target.")
            w1 = st.text_input("Why 1 (Direct Cause)", value="Press remains idle for 62 minutes while operators retrieve dies, pre-heat, and hand-torque 16 bolts.")
            w2 = st.text_input("Why 2", value="Dies are stored in the central tool crib without pre-staging carts or standardized bolt heights.")
            w3 = st.text_input("Why 3", value="Internal vs. external setup elements were never separated using SMED methodology.")
            w4 = st.text_input("Why 4", value="Changeover checklists focus only on safety lockouts rather than parallel pit-stop preparation.")
            w5 = st.text_input("Why 5 (Systemic Root Cause)", value="Absence of standardized SMED pre-staging infrastructure and quick-change hydraulic clamping.")
            action = st.text_area("Corrective & Preventive Action (CAPA)", value="Deploy rolling pre-staging carts with shadow-board tools and retrofit hydraulic quick-clamps on Press 201-204.")
            if st.form_submit_button("Save 5 Whys Analysis to Project Log"):
                insert_row("rca_logs", {
                    "project_id": pid,
                    "tool_type": "5 Whys",
                    "title": problem,
                    "summary": f"Root Cause: {w5} | Action: {action}",
                })
                st.success("5 Whys analysis saved to project repository.")

    # 3. Fishbone / Ishikawa
    with t_fish:
        st.markdown("**6M Ishikawa Cause-and-Effect Diagram Builder**")
        effect_statement = st.text_input("Problem Effect (Head of Fishbone)", value="Excessive Line B Stamping Scrap & Changeover Delays")
        c1, c2, c3 = st.columns(3)
        m_man = c1.text_area("People (Manpower)", value="Inconsistent shift changeover sequence\nNew operator training gap on feeder setup", height=95)
        m_mach = c2.text_area("Machines (Equipment)", value="Worn pneumatic feeder guide rails\nManual hex-bolt die clamping", height=95)
        m_meth = c3.text_area("Methods (Process)", value="Internal die pre-heating while press stopped\nNo visual pit-stop standard work", height=95)

        c4, c5, c6 = st.columns(3)
        m_mat = c4.text_area("Materials", value="Coil camber variation across steel lots\nResidual mill oil viscosity drift", height=95)
        m_meas = c5.text_area("Measurement", value="Manual caliper check every 500 strokes\nNo automated strip-edge optical sensor", height=95)
        m_env = c6.text_area("Environment", value="Poor task lighting behind Press 202\nCompressed air pressure drop during peak shift", height=95)

        # Visual Fishbone Schematic using Plotly
        categories = {
            "People": [x.strip() for x in m_man.splitlines() if x.strip()],
            "Machines": [x.strip() for x in m_mach.splitlines() if x.strip()],
            "Methods": [x.strip() for x in m_meth.splitlines() if x.strip()],
            "Materials": [x.strip() for x in m_mat.splitlines() if x.strip()],
            "Measurement": [x.strip() for x in m_meas.splitlines() if x.strip()],
            "Environment": [x.strip() for x in m_env.splitlines() if x.strip()],
        }
        fig = go.Figure()
        # Spine
        fig.add_trace(go.Scatter(x=[0, 10], y=[0, 0], mode="lines", line=dict(color="#0F2942", width=4), showlegend=False))
        fig.add_annotation(x=10.1, y=0, text=f"<b>EFFECT:</b><br>{effect_statement[:38]}", showarrow=False, xanchor="left", bgcolor="#FEE2E2", bordercolor="#DC2626", borderpad=6)

        bone_positions = [
            ("People", 2.0, 1), ("Machines", 5.0, 1), ("Methods", 8.0, 1),
            ("Materials", 2.0, -1), ("Measurement", 5.0, -1), ("Environment", 8.0, -1),
        ]
        for cat_name, x_base, direction in bone_positions:
            y_tip = 2.6 * direction
            x_tip = x_base - 1.1
            fig.add_trace(go.Scatter(x=[x_tip, x_base], y=[y_tip, 0], mode="lines", line=dict(color="#1D4ED8", width=2.2), showlegend=False))
            fig.add_annotation(x=x_tip, y=y_tip + (0.28 * direction), text=f"<b>{cat_name}</b>", showarrow=False, font=dict(color="#0F2942", size=12))
            for idx, item in enumerate(categories[cat_name][:3]):
                frac = 0.3 + idx * 0.25
                bx = x_base - 1.1 * frac
                by = y_tip * frac
                fig.add_annotation(x=bx - 0.15, y=by, text=f"• {item[:28]}", showarrow=False, xanchor="right", font=dict(size=10, color="#334155"))

        fig.update_xaxes(range=[-1.5, 13.5], visible=False)
        fig.update_yaxes(range=[-3.4, 3.4], visible=False)
        st.plotly_chart(apply_clean_layout(fig, "Ishikawa (Fishbone) Cause-and-Effect Diagram", height=420), use_container_width=True, theme=None)

    # 4. Process & Value Stream Mapping
    with t_vsm:
        st.markdown("**Current-State Value Stream Mapping (Batch of 500 Structural Brackets)**")
        default_vsm = pd.DataFrame([
            {"Step": "1. Coil Receiving & Staging", "Value_Added_Min": 5, "Non_Value_Added_Min": 180, "Bottleneck_Flag": "No", "Notes": "Forklift queue delay"},
            {"Step": "2. Blank & Piercing Press", "Value_Added_Min": 22, "Non_Value_Added_Min": 65, "Bottleneck_Flag": "No", "Notes": "Batch wait before forming"},
            {"Step": "3. Line B Forming & Stamping", "Value_Added_Min": 38, "Non_Value_Added_Min": 145, "Bottleneck_Flag": "Yes (Constraint)", "Notes": "99-min die changeover + feeder stops"},
            {"Step": "4. Deburr & Wash", "Value_Added_Min": 14, "Non_Value_Added_Min": 40, "Bottleneck_Flag": "No", "Notes": "Manual tote transfer"},
            {"Step": "5. Final CMM Audit & Pack", "Value_Added_Min": 11, "Non_Value_Added_Min": 30, "Bottleneck_Flag": "No", "Notes": "Quality hold queue"},
        ])
        edited_vsm = st.data_editor(default_vsm, num_rows="dynamic", use_container_width=True)

        total_va = edited_vsm["Value_Added_Min"].sum()
        total_nva = edited_vsm["Non_Value_Added_Min"].sum()
        total_lt = total_va + total_nva
        pce = (total_va / total_lt * 100) if total_lt > 0 else 0.0

        v1, v2, v3, v4 = st.columns(4)
        v1.metric("Total Lead Time", f"{total_lt:,.0f} min")
        v2.metric("Value-Added Time", f"{total_va:,.0f} min")
        v3.metric("Non-Value-Added / Wait", f"{total_nva:,.0f} min")
        v4.metric("Process Cycle Efficiency (PCE)", f"{pce:.1f}%", delta="Target: >= 25.0%")

        st.plotly_chart(plot_vsm_bars(edited_vsm), use_container_width=True, theme=None)

    # 5. Lean 8 Wastes Assessment
    with t_waste:
        st.markdown("**Lean 8 Wastes (TIMWOODS) Shop-Floor Severity Assessment**")
        wastes = [
            ("Defects", "Stamping burrs and CNC bore out-of-spec scrap requiring sorting."),
            ("Overproduction", "Running large stamping batch sizes to compensate for long changeovers."),
            ("Waiting", "Operators waiting on toolroom die pre-heating and coil staging."),
            ("Non-Utilized Talent", "Shift operators not involved in SMED pit-stop choreography."),
            ("Transportation", "Moving WIP totes 180 ft between Press Bay and Deburr cell."),
            ("Inventory", "2.5 days of excess WIP buffer queued ahead of Line B bottleneck."),
            ("Motion", "Operators walking 45 ft per changeover to fetch wrenches and shims."),
            ("Extra Processing", "Manual secondary deburring caused by worn stamping die clearance."),
        ]
        waste_scores = []
        cols_w = st.columns(2)
        for idx, (w_name, w_desc) in enumerate(wastes):
            with cols_w[idx % 2]:
                sc = st.slider(f"{w_name} — {w_desc}", 1, 5, 4 if w_name in ["Defects", "Waiting", "Motion"] else 2, key=f"w_{w_name}")
                waste_scores.append({"Waste": w_name, "Severity (1-5)": sc, "Observation": w_desc})
        w_df = pd.DataFrame(waste_scores).sort_values("Severity (1-5)", ascending=False)
        st.dataframe(w_df, use_container_width=True, hide_index=True)

    # 6. 5S Assessment
    with t_5s:
        st.markdown("**5S Workplace Organization Audit Scorecard (Line B Work Center)**")
        pillars = {
            "1. Sort (Seiri)": "Only active dies, gauges, and red-tagged obsolete fixtures separated.",
            "2. Set in Order (Seiton)": "Shadow boards, labeled floor lanes, and point-of-use SMED carts.",
            "3. Shine (Seiso)": "Press bed, optical sensors, and coolant sumps clean and leak-free.",
            "4. Standardize (Seiketsu)": "Visual work instructions and color-coded gauge limits posted.",
            "5. Sustain (Shitsuke)": "Daily Tier-1 shift audit completed and signed off > 90% of shifts.",
        }
        s_scores = {}
        for p_name, p_desc in pillars.items():
            s_scores[p_name] = st.slider(f"{p_name}: {p_desc}", 1, 5, 3, key=f"5s_{p_name}")
        avg_5s = sum(s_scores.values()) / len(s_scores)
        total_5s = sum(s_scores.values())
        st.metric("Composite 5S Audit Score", f"{total_5s} / 25 ({avg_5s:.1f} / 5.0)", delta="World-Class Target: >= 21 / 25")
