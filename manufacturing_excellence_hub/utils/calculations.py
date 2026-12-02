"""
Quantitative operational excellence, OEE, financial ROI, and simulation calculations.
"""
import pandas as pd


def compute_dashboard_kpis(df: pd.DataFrame, projects_df: pd.DataFrame) -> dict:
    if df.empty:
        return {
            "oee": 0.0, "availability": 0.0, "performance": 0.0, "quality": 0.0,
            "good_units": 0, "planned_units": 0, "attainment": 0.0,
            "downtime_hrs": 0.0, "changeover_hrs": 0.0, "scrap_rate": 0.0,
            "fpy": 0.0, "labor_prod": 0.0, "inefficiency_cost": 0.0,
            "open_projects": 0, "annualized_savings": 0.0,
        }

    total_units = df["total_units"].sum()
    good_units = df["good_units"].sum()
    scrap_units = df["scrap_units"].sum()
    planned_units = df["planned_units"].sum()

    scrap_rate = (scrap_units / total_units * 100) if total_units > 0 else 0.0
    attainment = (good_units / planned_units * 100) if planned_units > 0 else 0.0
    open_projects = int((projects_df["status"] != "Completed").sum()) if not projects_df.empty else 0
    ann_savings = float(projects_df["annualized_savings_forecast"].sum()) if not projects_df.empty else 0.0

    return {
        "oee": round(df["oee"].mean(), 1),
        "availability": round(df["availability"].mean(), 1),
        "performance": round(df["performance"].mean(), 1),
        "quality": round(df["quality"].mean(), 1),
        "good_units": int(good_units),
        "planned_units": int(planned_units),
        "attainment": round(attainment, 1),
        "downtime_hrs": round(df["total_downtime_hrs"].sum(), 1),
        "changeover_hrs": round(df["changeover_hrs"].mean() * 60, 1),  # avg min/day
        "scrap_rate": round(scrap_rate, 2),
        "fpy": round(df["fpy"].mean(), 1),
        "labor_prod": round(df["labor_productivity"].mean(), 2),
        "inefficiency_cost": round(df["inefficiency_cost"].sum(), 0),
        "open_projects": open_projects,
        "annualized_savings": round(ann_savings, 0),
    }


def simulate_improvement_scenario(
    current_unplanned_dt_hrs_day: float,
    current_changeover_hrs_day: float,
    current_rate_units_hr: float,
    current_scrap_pct: float,
    target_dt_reduction_pct: float,
    target_co_reduction_pct: float,
    target_scrap_reduction_pct: float,
    labor_hours_saved_day: float,
    labor_rate_hr: float,
    unit_contribution_margin: float,
    unit_scrap_cost: float,
    project_cost: float,
    operating_days_yr: int,
    planned_hrs_day: float = 16.0,
) -> dict:
    """
    Calculate modeled operational capacity and financial impact for an improvement scenario.
    All outputs represent illustrative modeled projections.
    """
    dt_hrs_recovered_day = current_unplanned_dt_hrs_day * (target_dt_reduction_pct / 100.0)
    co_hrs_recovered_day = current_changeover_hrs_day * (target_co_reduction_pct / 100.0)
    total_hrs_recovered_day = dt_hrs_recovered_day + co_hrs_recovered_day
    annual_hrs_recovered = total_hrs_recovered_day * operating_days_yr

    # Baseline production volume
    baseline_operating_hrs_day = max(0.0, planned_hrs_day - current_unplanned_dt_hrs_day - current_changeover_hrs_day)
    baseline_annual_units = baseline_operating_hrs_day * current_rate_units_hr * operating_days_yr

    # Capacity recovered from uptime
    additional_units_from_uptime = annual_hrs_recovered * current_rate_units_hr

    # Scrap reduction savings on baseline + recovered volume
    baseline_scrap_rate = current_scrap_pct / 100.0
    new_scrap_rate = baseline_scrap_rate * (1.0 - target_scrap_reduction_pct / 100.0)
    scrap_units_saved = baseline_annual_units * (baseline_scrap_rate - new_scrap_rate)

    capacity_financial_benefit = additional_units_from_uptime * unit_contribution_margin
    scrap_financial_benefit = scrap_units_saved * unit_scrap_cost
    labor_financial_benefit = labor_hours_saved_day * labor_rate_hr * operating_days_yr

    annualized_benefit = capacity_financial_benefit + scrap_financial_benefit + labor_financial_benefit
    monthly_benefit = annualized_benefit / 12.0

    roi_pct = ((annualized_benefit - project_cost) / project_cost * 100.0) if project_cost > 0 else 0.0
    payback_months = (project_cost / monthly_benefit) if monthly_benefit > 0 else float("inf")
    capacity_gain_pct = (annual_hrs_recovered / (baseline_operating_hrs_day * operating_days_yr) * 100.0) if baseline_operating_hrs_day > 0 else 0.0

    return {
        "annual_hrs_recovered": round(annual_hrs_recovered, 1),
        "capacity_gain_pct": round(capacity_gain_pct, 1),
        "additional_units": int(round(additional_units_from_uptime)),
        "scrap_units_saved": int(round(scrap_units_saved)),
        "capacity_benefit": round(capacity_financial_benefit, 0),
        "scrap_benefit": round(scrap_financial_benefit, 0),
        "labor_benefit": round(labor_financial_benefit, 0),
        "annualized_benefit": round(annualized_benefit, 0),
        "monthly_benefit": round(monthly_benefit, 0),
        "roi_pct": round(roi_pct, 1),
        "payback_months": round(payback_months, 1) if payback_months != float("inf") else 999.0,
    }
