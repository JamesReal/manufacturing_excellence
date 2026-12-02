"""
Export utilities for generating management-ready Markdown closure reports and CSV datasets.
Uses standard Python/pandas only (standard library and pandas only).
"""
import pandas as pd
from datetime import datetime


def generate_project_closure_markdown(project: dict, risks_df: pd.DataFrame, schedule_df: pd.DataFrame) -> str:
    roi = 0.0
    if project.get("actual_spend", 0) > 0:
        roi = ((project.get("annualized_savings_forecast", 0) - project["actual_spend"]) / project["actual_spend"]) * 100

    return f"""# EXECUTIVE PROJECT CLOSURE & CONTINUOUS IMPROVEMENT SUMMARY
**Company:** Meridian Precision Manufacturing (Illustrative Portfolio Demonstration)
**Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M")}
**Project ID:** {project.get('project_id')} — {project.get('name')}
**Production Line:** {project.get('line')}
**Project Sponsor:** {project.get('sponsor')} | **Project Lead:** {project.get('owner')}
**Current DMAIC Stage:** {project.get('dmaic_stage')} | **PM Phase:** {project.get('pm_phase')} | **Status:** {project.get('status')}

---

## 1. Executive Problem Statement & Business Case
- **Problem Statement:** {project.get('problem_statement')}
- **Business Case:** {project.get('business_case')}
- **Project Objective:** {project.get('objective')}
- **Scope & Exclusions:** {project.get('scope')}

## 2. Baseline vs. Target Operational Metrics
- **Baseline Performance:** {project.get('baseline_metric')}
- **Target Performance:** {project.get('target_metric')}
- **Critical-to-Quality (CTQ):** {project.get('ctq_requirements')}

## 3. Root Cause Findings & Countermeasures
- **Validated Root Causes:** {project.get('root_causes')}
- **Implemented Countermeasures:** {project.get('countermeasures')}
- **Pilot Validation Results:** {project.get('pilot_results')}

## 4. Financial Impact & Benefit Classification
*(Note: All financial figures distinguish modeled/forecast projections from pilot-validated and verified realized results.)*
- **Planned Budget:** ${project.get('planned_budget', 0):,.2f}
- **Actual Expenditure to Date:** ${project.get('actual_spend', 0):,.2f}
- **Forecast Total Expenditure:** ${project.get('forecast_spend', 0):,.2f}
- **Forecast Annualized Savings (Modeled):** ${project.get('annualized_savings_forecast', 0):,.2f}
- **Pilot-Validated Annualized Run-Rate:** ${project.get('annualized_savings_pilot', 0):,.2f}
- **Verified Realized Savings (Booked):** ${project.get('annualized_savings_realized', 0):,.2f}
- **Projected ROI (on Actual Spend):** {roi:.1f}%

## 5. Sustain & Control Plan Handover
- **Process Owner:** {project.get('kpi_owner')}
- **Monitoring Frequency:** {project.get('monitoring_freq')}
- **Acceptable Operating Ranges:** {project.get('operating_ranges')}
- **Out-of-Control Escalation Triggers:** {project.get('escalation_triggers')}
- **Standard Operating Procedure:** {project.get('sop_ref')}
"""


def export_portfolio_csv(projects_df: pd.DataFrame) -> bytes:
    return projects_df.to_csv(index=False).encode("utf-8")


def export_telemetry_summary_csv(telemetry_df: pd.DataFrame) -> bytes:
    summary = telemetry_df.groupby(["facility", "line"], as_index=False)[
        ["oee", "availability", "performance", "quality", "good_units", "scrap_units", "inefficiency_cost"]
    ].mean().round(2)
    return summary.to_csv(index=False).encode("utf-8")
