# Manufacturing Excellence Hub

An enterprise-style operational excellence, continuous improvement, and project delivery platform built with **Python** and **Streamlit**.

> **Portfolio Disclaimer:** All company details (*Meridian Precision Manufacturing*), shop-floor telemetry, project logs, and modeled financial savings in this application are synthetic illustrative datasets designed to demonstrate operational excellence and project management workflows.

---

## Key Capabilities & Modules

1. **Continuous Improvement Dashboard**
   - Tracks OEE (Availability, Performance, Quality), First-Pass Yield (FPY), schedule attainment, downtime, scrap rates, labor productivity, and cost of inefficiency across facilities and production lines.
   - Highlights bottlenecks using Theory of Constraints diagnosis and Pareto loss analysis.
2. **DMAIC Project Manager (Six Sigma)**
   - End-to-end project lifecycle across **Define, Measure, Analyze, Improve, and Control** gates.
   - Supports creating new improvement initiatives, advancing phase gates, documenting CTQs, root causes, pilot results, and control plans.
3. **Project Management Workspace (PMI / PMBOK)**
   - Project Charter, WBS Milestone Schedule with interactive Plotly Gantt chart, Risk Register (Probability x Impact scoring), Stakeholder Register, Resource Utilization matrix, and Budget variance tracking.
4. **Agile Project Board**
   - Interactive 5-column Kanban board (`Backlog`, `To Do`, `In Progress`, `Review`, `Done`) with WIP limit alerts, sprint filtering, task creation/movement, and Sprint Burndown tracking.
5. **Root Cause & Process Analysis Toolkit**
   - Dynamic 80/20 Pareto analysis, interactive 5 Whys drill-down, 6M Fishbone (Ishikawa) diagram generator, Value Stream Mapping (VA vs. NVA Lead Time & Process Cycle Efficiency), Lean 8 Wastes assessment, and 5S workplace audit scorecard.
6. **Results, Financial Impact & Scenario Simulator**
   - Distinguishes **Modeled Forecast**, **Pilot-Validated Run-Rate**, and **Verified Realized Savings**.
   - Interactive sensitivity simulator computing recovered capacity hours, units, annualized financial benefit, ROI, and payback period.
   - Exports executive project closure summaries (`.md`) and portfolio workbooks (`.xlsx`).

---

## Project Structure

```text
manufacturing_excellence_hub/
├── app.py                        # Main Streamlit entry point & navigation
├── requirements.txt              # Python dependencies
├── README.md                     # Documentation & deployment guide
├── assets/
│   └── styles.css                # Enterprise UI styling
├── data/
│   └── synthetic_data.py         # Coherent synthetic telemetry & seed projects
├── modules/
│   ├── dashboard.py              # Module 1: CI Dashboard
│   ├── dmaic.py                  # Module 2: DMAIC Lifecycle Manager
│   ├── project_management.py     # Module 3: PMBOK Workspace
│   ├── agile_board.py            # Module 4: Agile Kanban & Sprints
│   ├── root_cause.py             # Module 5: Lean Six Sigma RCA & VSM
│   └── financial_impact.py       # Module 6: Financial Impact & Simulator
└── utils/
    ├── calculations.py           # OEE, ROI, payback & scenario math
    ├── charts.py                 # Standardized enterprise Plotly charts
    ├── database.py               # SQLite persistence & demo reset
    └── exports.py                # Markdown & Excel report generators
```

---

## Local Setup & Running

```bash
# 1. Clone or unzip the project folder
cd manufacturing_excellence_hub

# 2. Install dependencies
pip install -r requirements.txt

# 3. Launch Streamlit
streamlit run app.py
```

## Deploying to Streamlit Community Cloud

1. Push the `manufacturing_excellence_hub` repository to GitHub.
2. Open [share.streamlit.io](https://share.streamlit.io/) and select **New app**.
3. Choose your repository, branch, and set **Main file path** to `app.py`.
4. Click **Deploy**. SQLite initializes automatically on startup with seeded demonstration records.
