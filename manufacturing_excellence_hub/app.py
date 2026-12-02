"""
Manufacturing Excellence Hub — Main Streamlit Application Entry Point
Demonstrates Operational Excellence, Lean Six Sigma (DMAIC), PMI/PMBOK Project Delivery,
Agile Kanban Execution, Root Cause Analysis, Financial Impact Modeling, and Data Lineage Transparency.
"""
from pathlib import Path
import streamlit as st

from data.synthetic_data import generate_production_telemetry, get_downtime_and_defect_logs
from utils.database import init_db, fetch_df
from utils.methodology_guide import render_data_pipeline_and_formulas
from modules.dashboard import render_dashboard
from modules.dmaic import render_dmaic
from modules.project_management import render_project_management
from modules.agile_board import render_agile_board
from modules.root_cause import render_root_cause
from modules.financial_impact import render_financial_impact

st.set_page_config(
    page_title="Manufacturing Excellence Hub | Operational Excellence & CI Platform",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Load Enterprise Light-Only CSS
css_path = Path(__file__).parent / "assets" / "styles.css"
if css_path.exists():
    st.markdown(f"<style>{css_path.read_text()}</style>", unsafe_allow_html=True)

# Initialize SQLite persistence
init_db(force_reset=False)


@st.cache_data
def load_operational_datasets():
    return generate_production_telemetry(seed=42), get_downtime_and_defect_logs()


telemetry_df, pareto_df = load_operational_datasets()
projects_df = fetch_df("projects")
tasks_df = fetch_df("tasks")
risks_df = fetch_df("risks")
stakeholders_df = fetch_df("stakeholders")
schedule_df = fetch_df("schedule")

# Sidebar Navigation & Portfolio Context
with st.sidebar:
    st.markdown("### MERIDIAN PRECISION MFG")
    st.caption("Enterprise Operational Excellence & CI Delivery Hub (Light Theme)")
    st.divider()

    nav_options = [
        "1. Continuous Improvement Dashboard",
        "2. DMAIC Project Manager",
        "3. Project Management Workspace",
        "4. Agile Project Board",
        "5. Root Cause & Process Analysis",
        "6. Results & Financial Impact",
        "7. Beginner's Glossary, Pipeline & Formulas",
    ]
    selected_module = st.radio(
        "Platform Modules",
        nav_options,
        help="Navigate across operational dashboards, DMAIC gates, PMBOK controls, Agile Kanban, RCA tools, financial simulation, and data lineage documentation.",
    )

    st.divider()
    st.markdown("**Portfolio Ecosystem**")
    st.markdown(
        """
        - [Portfolio Overview](https://portfolio-site.jreal88.workers.dev/)
        - [Production Planning & Constraints](https://manufacturingportfolio-sop6gpqxjuapqms5fntep4.streamlit.app/)
        - [Chemical & CIP Time Optimizer](https://cipoptimizerpy-mz2u86horpql9znpscawvf.streamlit.app/)
        """
    )

    st.divider()
    st.caption("All facility telemetry, company records, and financial savings are illustrative synthetic demonstration data.")
    if st.button(
        "Reset Demo Database",
        use_container_width=True,
        help="Restore SQLite tables (`projects`, `tasks`, `risks`, `stakeholders`, `schedule`) to initial seeded demonstration records.",
    ):
        init_db(force_reset=True)
        st.success("Demo database restored to initial state.")
        st.rerun()

# Enterprise Top Banner
st.markdown(
    """
    <div class="top-header">
        <h1>Manufacturing Excellence Hub</h1>
        <p>Integrated Operational Analytics, Lean Six Sigma (DMAIC), PMBOK Governance & Financial Impact Platform — Meridian Precision Manufacturing (Illustrative Demo)</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Route Active Module
if selected_module.startswith("1."):
    render_dashboard(telemetry_df, pareto_df, projects_df)
elif selected_module.startswith("2."):
    render_dmaic(projects_df)
elif selected_module.startswith("3."):
    render_project_management(projects_df, schedule_df, risks_df, stakeholders_df)
elif selected_module.startswith("4."):
    render_agile_board(tasks_df, projects_df)
elif selected_module.startswith("5."):
    render_root_cause(pareto_df, projects_df)
elif selected_module.startswith("6."):
    render_financial_impact(projects_df, telemetry_df, risks_df, schedule_df)
elif selected_module.startswith("7."):
    render_data_pipeline_and_formulas()
