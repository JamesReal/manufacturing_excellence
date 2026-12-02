"""
Centralized Formula Definitions, Plain-English First-Year Student Guides,
Acronym Glossary, Data Pipeline Architecture, and Metric Lineage Registry.
"""
import streamlit as st
import pandas as pd

KPI_DEFINITIONS = {
    "oee": {
        "label": "Overall Equipment Effectiveness (OEE)",
        "formula": "Availability × Performance × Quality",
        "tooltip": (
            "What it is: The gold-standard report card for a factory machine (from 0% to 100%). "
            "It multiplies three scores together: (1) Was the machine running when scheduled? (Availability), "
            "(2) Did it run at full top speed? (Performance), and (3) Did it make good parts without scrap? (Quality). "
            "Why it matters: A machine might look busy, but if it stops often, runs slowly, or makes bad parts, "
            "you lose money. World-class factories aim for 78% to 85%+."
        ),
        "source": "PLC (Programmable Logic Controller) Cycle Counter + MES (Manufacturing Execution System) Downtime Logs + Quality Inspection Gate",
    },
    "availability": {
        "label": "Availability (Uptime %)",
        "formula": "Operating Time / Planned Production Time",
        "tooltip": (
            "What it is: The percentage of scheduled shift time that the machine was actually running and making parts. "
            "Formula: ((Planned Hours - Unplanned Breakdowns - Setup/Changeover Time) / Planned Hours) × 100. "
            "Why it matters: Every minute a bottleneck machine sits stopped for a breakdown or a slow tool swap is lost revenue you can never get back."
        ),
        "source": "PLC (Programmable Logic Controller) Machine State Tags & Operator Downtime Tablet",
    },
    "performance": {
        "label": "Performance (Speed %)",
        "formula": "(Actual Output / Operating Hrs) / Ideal Run Speed",
        "tooltip": (
            "What it is: How fast the machine ran compared to its engineering nameplate speed (like driving 50 mph in a 60 mph zone = 83.3%). "
            "Why it matters: Small hiccups—like parts briefly jamming on a conveyor or an operator slowing down a machine—add up to huge hidden capacity losses."
        ),
        "source": "PLC (Programmable Logic Controller) Part-Out Optical Sensor vs. Engineering Standard Routing",
    },
    "quality": {
        "label": "Quality / First-Pass Yield (FPY)",
        "formula": "Good Units / Total Produced Units",
        "tooltip": (
            "What it is: The percentage of parts made right the very first time without needing rework or being thrown in the scrap bin. "
            "First-Pass Yield (FPY) strictly counts parts that pass inspection on the first try. "
            "Why it matters: Making defective parts wastes raw materials, electricity, machine time, and worker wages—and risks shipping bad parts to customers."
        ),
        "source": "Inline Vision / CMM (Coordinate Measuring Machine) Gauges & Scrap Weigh-Scale Logs",
    },
    "attainment": {
        "label": "Schedule Attainment",
        "formula": "Good Units Delivered / Planned Schedule Units",
        "tooltip": (
            "What it is: Did the factory actually finish the number of good parts promised to customers on today's production schedule? "
            "Why it matters: Falling below 100% means late customer shipments, angry buyers, or expensive overtime shifts to catch up."
        ),
        "source": "ERP (Enterprise Resource Planning) Production Orders vs. Finished Goods Warehouse Receipt",
    },
    "downtime": {
        "label": "Total Downtime (Stoppage Hrs)",
        "formula": "Unplanned Breakdowns + Changeover Time",
        "tooltip": (
            "What it is: Total hours the production line sat idle during paid shift hours, split into unplanned breakdowns (motors failing, sensors jamming) "
            "and planned changeovers (swapping dies/tools to switch from Product A to Product B). "
            "Why it matters: Cutting changeover time using SMED (Single-Minute Exchange of Die) unlocks free factory capacity without buying new machines."
        ),
        "source": "Andon (Visual Shop-Floor Alert System) & PLC Fault Event Log",
    },
    "scrap_rate": {
        "label": "Scrap Rate (Defect Waste %)",
        "formula": "Scrapped Units / Total Produced Units",
        "tooltip": (
            "What it is: The percentage of parts ruined beyond repair during manufacturing. Target is <= 2.50%. "
            "Why it matters: Scrap is pure profit going straight into the dumpster—you paid for the metal, labor, and machine time, yet get $0 in sales."
        ),
        "source": "Quality NCMR (Non-Conformance Material Report) Log",
    },
    "labor_prod": {
        "label": "Labor Productivity",
        "formula": "Good Units Produced / Direct Labor Hours",
        "tooltip": (
            "What it is: How many good, sellable parts each shop-floor worker produces per hour worked. "
            "Why it matters: Higher labor productivity lowers the labor cost per part, keeping the factory competitive without cutting wages."
        ),
        "source": "Timekeeping Shift Roster + Good Output Count",
    },
    "inefficiency_cost": {
        "label": "Cost of Inefficiency (COPQ)",
        "formula": "(Scrap Units × Unit Cost) + (Downtime Hrs × Hourly Burden)",
        "tooltip": (
            "What it is: Also called Cost of Poor Quality (COPQ) plus lost capacity burden. It converts wasted parts and stopped machines into real dollars lost. "
            "Why it matters: Executives approve engineering budgets based on dollars saved—translating minutes and scrap into dollars justifies fixing root causes."
        ),
        "source": "Standard Cost Accounting BOM (Bill of Materials) + Downtime Ledger",
    },
    "ci_pipeline": {
        "label": "Active CI (Continuous Improvement) Pipeline",
        "formula": "SUM(Modeled Annualized Savings of Open Projects)",
        "tooltip": (
            "What it is: The number of active Continuous Improvement (CI) engineering projects currently underway and their projected yearly dollar savings. "
            "Why it matters: Shows leadership whether the engineering team has enough high-impact projects in progress to hit annual cost and quality targets."
        ),
        "source": "SQLite `projects` Governance Database Table",
    },
}


ACRONYM_GLOSSARY = [
    ("5S", "Sort, Set in Order, Shine, Standardize, Sustain", "A 5-step Japanese workplace organization method that keeps tools clean, labeled, and right where workers need them so nobody wastes time searching."),
    ("5 Whys", "Five Whys Root Cause Analysis", "Asking 'Why?' five times in a row to peel back surface symptoms and uncover the true systemic process failure."),
    ("8 Wastes (TIMWOODS)", "Transportation, Inventory, Motion, Waiting, Overproduction, Over-processing, Defects, Skills", "The 8 types of non-value-adding activity in Lean manufacturing that consume time and money without adding value the customer pays for."),
    ("Andon", "Shop-Floor Visual & Audio Alert System", "A signal light or screen on a machine that alerts engineers and supervisors immediately when an operator spots a defect or machine stop."),
    ("BOM", "Bill of Materials", "The complete 'recipe' or parts list of raw materials, components, and costs required to build one finished product."),
    ("CAPA", "Corrective and Preventive Action", "Formal engineering steps taken to fix an existing problem (Corrective) and update procedures so it never happens again (Preventive)."),
    ("CI", "Continuous Improvement", "An ongoing, everyday effort to make products, processes, and equipment incrementally safer, faster, and higher quality."),
    ("CMM", "Coordinate Measuring Machine", "A high-precision robotic inspection probe that measures the exact 3D dimensions of a machined or stamped part down to microns."),
    ("COPQ", "Cost of Poor Quality", "The total money a company loses because things were not made right the first time (scrap, rework, warranty returns, inspection)."),
    ("CTQ", "Critical-to-Quality", "The specific measurable features of a part (like hole diameter ±0.05 mm) that matter most to the customer."),
    ("DMAIC", "Define, Measure, Analyze, Improve, Control", "The 5-step Six Sigma problem-solving roadmap used to fix broken processes using real data instead of guesswork."),
    ("ERP", "Enterprise Resource Planning", "The central company business software (like SAP or NetSuite) that tracks customer orders, inventory, schedules, and accounting."),
    ("FPY", "First-Pass Yield", "The percentage of units that pass quality inspection on the very first run without needing repair or rework."),
    ("Gage R&R", "Gage Repeatability and Reproducibility", "A statistical test proving that our measuring tools (calipers, sensors) give consistent readings regardless of who measures the part."),
    ("KPI", "Key Performance Indicator", "A vital score (like OEE or Scrap Rate) used to track whether a factory or project is succeeding."),
    ("Lean", "Lean Manufacturing (Toyota Production System)", "A philosophy focused on eliminating waste, reducing waiting time, and flowing parts smoothly to the customer."),
    ("MES", "Manufacturing Execution System", "Shop-floor software that tracks real-time machine status, batch genealogy, and operator logs between ERP and machines."),
    ("MSA", "Measurement System Analysis", "Checking that sensors and gauges are accurate before trusting the data they collect."),
    ("NCMR", "Non-Conformance Material Report", "A quality tag/record documenting parts that failed engineering specifications so they are quarantined from good stock."),
    ("NVA", "Non-Value-Added Time", "Time a part spends waiting in queues, being moved by forklifts, or sitting in storage—customers don't want to pay for this."),
    ("OEE", "Overall Equipment Effectiveness", "Availability × Performance × Quality; the single best metric showing how effectively a machine turns scheduled time into good parts."),
    ("P&L", "Profit and Loss Statement", "A company's official financial income statement showing revenue, costs, and net profit."),
    ("PCE", "Process Cycle Efficiency", "Value-Added Time ÷ Total Lead Time; measures what percentage of total factory time is actually spent transforming the product."),
    ("PLC", "Programmable Logic Controller", "The rugged industrial computer mounted inside a machine that controls motors, sensors, and counts every cycle."),
    ("PMBOK / PMI", "Project Management Body of Knowledge / Project Management Institute", "The global standard framework for planning project scope, schedules, budgets, risks, and stakeholders."),
    ("RCA", "Root Cause Analysis", "Structured detective work to find the underlying reason a defect or breakdown happened rather than just putting a band-aid on it."),
    ("ROI", "Return on Investment", "((Annual Financial Savings - Project Cost) ÷ Project Cost) × 100; measures how much financial return a project generates per dollar spent."),
    ("Six Sigma", "Six Sigma Quality Methodology", "A data-driven engineering method aimed at reducing process variation so defects drop below 3.4 per million opportunities."),
    ("SMART", "Specific, Measurable, Achievable, Relevant, Time-bound", "Rules for writing clear project goals (e.g., 'Cut Line B changeover from 99 min to 50 min by March 15')."),
    ("SMED", "Single-Minute Exchange of Die", "A Lean technique for speeding up machine changeovers (like a NASCAR pit crew) by prepping tools offline before stopping the machine."),
    ("SOP", "Standard Operating Procedure", "Step-by-step illustrated instructions showing operators the safest, best-known way to run a machine or changeover."),
    ("SPC", "Statistical Process Control", "Using live control charts with upper/lower limits to catch machine drift early before it starts making bad parts."),
    ("TOC", "Theory of Constraints", "A management principle stating every factory has one main bottleneck—improving anything other than the bottleneck won't increase total plant output."),
    ("VA", "Value-Added Time", "The exact seconds/minutes a machine is physically cutting, stamping, or welding a part into something the customer pays for."),
    ("VSM", "Value Stream Mapping", "A visual flowchart of every step, wait time, and value-added second from raw material arrival to finished product shipping."),
    ("WBS", "Work Breakdown Structure", "Breaking a large project down into smaller, manageable tasks and milestones with owners and due dates."),
    ("WIP", "Work-In-Progress", "Half-finished parts sitting between machines on the factory floor, or active tasks currently being worked on in Kanban."),
]


def render_beginner_banner(title: str, what_it_is: str, why_it_matters: str, key_terms: str):
    """Reusable plain-English 'First-Year Student Explainer' box placed cleanly at the top of each module."""
    with st.expander(f"New to Manufacturing & Continuous Improvement? Click to learn how '{title}' works", expanded=False):
        st.markdown(
            f"""
            - **What You Are Looking At:** {what_it_is}
            - **Why It Matters in the Real World:** {why_it_matters}
            - **Acronyms Used Here:** {key_terms}
            """
        )


def render_data_pipeline_and_formulas():
    st.markdown('<div class="section-header">Beginner\'s Guide: Acronym Glossary, Data Pipeline & Formula Reference</div>', unsafe_allow_html=True)

    st.info(
        "**Welcome! Start Here if Any Term Looks Unfamiliar:** Factories use lots of 3- and 4-letter acronyms. "
        "Below you will find: (1) an **A-to-Z Acronym & Concept Dictionary** written in plain English, "
        "(2) a step-by-step walkthrough of how raw machine signals become executive dashboards, and "
        "(3) every exact mathematical formula used in this app."
    )

    st.markdown("### 1. Complete A-to-Z Acronym & Concept Dictionary (Plain-English Guide)")
    st.caption("Every acronym and engineering term used across all 7 tabs of this platform, spelled out and explained.")
    glossary_df = pd.DataFrame(
        ACRONYM_GLOSSARY,
        columns=["Acronym / Term", "Full Name (Spelled Out)", "Plain-English Explanation & Why It Matters"],
    )
    st.dataframe(glossary_df, use_container_width=True, hide_index=True)

    st.markdown("### 2. How Factory Data Flows From a Machine to This Screen (5 Stages)")
    stages = [
        ("Stage 1: Shop-Floor Sensors", "PLCs (machine computers), Andon fault lights, CMM inspection probes, and ERP schedules record every part and stop."),
        ("Stage 2: Daily Shift Summary", "Raw events are grouped into 270 shift-day rows (90 days × 3 production lines) with standard part costs and target speeds."),
        ("Stage 3: KPI Formula Engine", "Python (`utils/calculations.py`) calculates OEE, Availability, Performance, Quality, Scrap %, and Cost of Inefficiency."),
        ("Stage 4: Live Project Database", "SQLite (`utils/database.py`) saves your DMAIC charters, Kanban cards, risks, milestones, and 5-Whys investigations."),
        ("Stage 5: Visuals & What-If Simulator", "Interactive charts (`utils/charts.py`) and the Financial Simulator let engineers test fixes and export reports."),
    ]
    cols = st.columns(5)
    for col, (title, desc) in zip(cols, stages):
        with col.container(border=True):
            st.markdown(f"**{title}**")
            st.caption(desc)

    st.markdown("### 3. Every Mathematical Formula Explained Step-by-Step")
    formula_rows = [
        {
            "Metric / Output": "Availability (%)",
            "Exact Formula": "((Planned_Hrs - Unplanned_DT_Hrs - Changeover_Hrs) / Planned_Hrs) × 100",
            "Plain-English Meaning": "Out of 16 scheduled shift hours, what % of time was the machine actually running?",
            "Industry Standard": "SEMI E10 / ISO 22400 Availability",
        },
        {
            "Metric / Output": "Performance (%)",
            "Exact Formula": "(Total_Units_Produced / (Operating_Hrs × Ideal_Run_Rate)) × 100",
            "Plain-English Meaning": "While running, did the machine hit its full engineering speed or slow down?",
            "Industry Standard": "ISO 22400 Speed Effectiveness",
        },
        {
            "Metric / Output": "Quality (%)",
            "Exact Formula": "((Total_Units_Produced - Scrap_Units) / Total_Units_Produced) × 100",
            "Plain-English Meaning": "Out of every 100 parts made, how many passed inspection without being scrapped?",
            "Industry Standard": "ISO 22400 Quality Ratio",
        },
        {
            "Metric / Output": "Overall Equipment Effectiveness (OEE)",
            "Exact Formula": "(Availability / 100) × (Performance / 100) × (Quality / 100) × 100",
            "Plain-English Meaning": "Combined machine health score (Uptime × Speed × Quality). World-class target is >= 78%.",
            "Industry Standard": "TPM (Total Productive Maintenance) OEE",
        },
        {
            "Metric / Output": "Cost of Inefficiency ($)",
            "Exact Formula": "(Scrap_Units × Unit_Cost) + (Total_DT_Hrs × Ideal_Rate × Unit_Cost × 0.35)",
            "Plain-English Meaning": "Total dollars burned on ruined scrap parts plus idle machine overhead during stoppages.",
            "Industry Standard": "COPQ (Cost of Poor Quality) + Burden",
        },
        {
            "Metric / Output": "Simulator: Annual Hours Recovered",
            "Exact Formula": "((Unplanned_DT × DT_Red_%) + (Changeover_DT × CO_Red_%)) × Operating_Days_Yr",
            "Plain-English Meaning": "How many extra hours of production time per year we unlock by cutting breakdowns and setups.",
            "Industry Standard": "TOC (Theory of Constraints) Time Gain",
        },
        {
            "Metric / Output": "Simulator: Annualized Benefit ($)",
            "Exact Formula": "(Recovered_Hrs × Rate × Unit_Margin) + (Scrap_Avoided × Scrap_Cost) + (Labor_Saved × Rate × Days)",
            "Plain-English Meaning": "Total yearly dollar gain from extra good parts sold + scrap avoided + labor hours saved.",
            "Industry Standard": "Managerial Cost Accounting",
        },
        {
            "Metric / Output": "Return on Investment (ROI %)",
            "Exact Formula": "((Annualized_Benefit - Project_Cost) / Project_Cost) × 100",
            "Plain-English Meaning": "For every $1 spent fixing the machine, how much net profit does it return in Year 1?",
            "Industry Standard": "First-Year Capital / Kaizen ROI",
        },
        {
            "Metric / Output": "Payback Period (Months)",
            "Exact Formula": "Project_Cost / (Annualized_Benefit / 12)",
            "Plain-English Meaning": "How many months it takes for the monthly savings to pay back the upfront project cost.",
            "Industry Standard": "Simple Cash Payback Horizon",
        },
        {
            "Metric / Output": "Process Cycle Efficiency (PCE %)",
            "Exact Formula": "(Value_Added_Time_Min / (Value_Added_Time_Min + Non_Value_Added_Time_Min)) × 100",
            "Plain-English Meaning": "What % of a part's time in the factory is spent actually being built vs. sitting in queues?",
            "Industry Standard": "Lean Value Stream Flow Metric",
        },
    ]
    st.dataframe(pd.DataFrame(formula_rows), use_container_width=True, hide_index=True)

    st.markdown("### 4. Meet the 3 Factory Lines in This Simulation")
    line_params = pd.DataFrame([
        {
            "Facility": "Plant 1 — Midwest Assembly",
            "Production Line": "Line A — CNC (Computer Numerical Control) Machining Cell",
            "Product Built": "Precision Aluminum Housings",
            "Schedule & Speed": "16 hrs/day | 85 units/hr | $42.50/unit",
            "Crew": "6 operators",
            "What Is Happening Here": "High-precision metal cutting; struggles slightly with spindle heat drift causing 3.2% scrap.",
        },
        {
            "Facility": "Plant 1 — Midwest Assembly",
            "Production Line": "Line B — Automated Stamping & Press (MAIN BOTTLENECK)",
            "Product Built": "Structural Steel Brackets",
            "Schedule & Speed": "16 hrs/day | 140 units/hr | $18.75/unit",
            "Crew": "5 operators",
            "What Is Happening Here": "Lowest OEE (~63%). Takes 99 minutes to swap heavy stamping dies and suffers feeder jams.",
        },
        {
            "Facility": "Plant 2 — South Finishing",
            "Production Line": "Line C — Robotic Weld & Final Assembly (BENCHMARK)",
            "Product Built": "Sub-Assembly Modules",
            "Schedule & Speed": "16 hrs/day | 60 units/hr | $68.00/unit",
            "Crew": "8 operators",
            "What Is Happening Here": "Best-performing line (~83% OEE) after engineers standardized robotic weld tip maintenance.",
        },
    ])
    st.dataframe(line_params, use_container_width=True, hide_index=True)
