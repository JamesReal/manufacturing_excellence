"""
Synthetic operational and continuous improvement datasets for Meridian Precision Manufacturing.
All records, facility metrics, and modeled savings are illustrative demonstration data.
"""
import numpy as np
import pandas as pd
from datetime import date, timedelta


def generate_production_telemetry(seed: int = 42) -> pd.DataFrame:
    """Generate 90 days of daily shift/line telemetry across 3 generic manufacturing lines."""
    rng = np.random.default_rng(seed)
    end_dt = date(2026, 11, 30)
    dates = [end_dt - timedelta(days=i) for i in range(89, -1, -1)]

    lines = [
        {
            "facility": "Plant 1 — Midwest Assembly",
            "line": "Line A — CNC Machining Cell",
            "product_family": "Precision Housings",
            "planned_hrs": 16.0,
            "ideal_rate": 85.0,  # units / hr
            "unit_cost": 42.50,
            "base_unplanned_dt": 1.45,
            "base_changeover_dt": 1.15,
            "base_perf": 0.91,
            "base_scrap": 0.032,
            "operators": 6,
        },
        {
            "facility": "Plant 1 — Midwest Assembly",
            "line": "Line B — Automated Stamping & Press",
            "product_family": "Structural Brackets",
            "planned_hrs": 16.0,
            "ideal_rate": 140.0,
            "unit_cost": 18.75,
            "base_unplanned_dt": 2.35,  # Bottleneck / primary improvement opportunity
            "base_changeover_dt": 1.65,
            "base_perf": 0.86,
            "base_scrap": 0.054,
            "operators": 5,
        },
        {
            "facility": "Plant 2 — South Finishing",
            "line": "Line C — Robotic Weld & Final Assembly",
            "product_family": "Sub-Assembly Modules",
            "planned_hrs": 16.0,
            "ideal_rate": 60.0,
            "unit_cost": 68.00,
            "base_unplanned_dt": 0.95,
            "base_changeover_dt": 0.85,
            "base_perf": 0.94,
            "base_scrap": 0.021,
            "operators": 8,
        },
    ]

    records = []
    for idx, d in enumerate(dates):
        # Slight upward trend on Line B in last 20 days to reflect pilot countermeasures
        pilot_factor = max(0.0, (idx - 70) / 20.0)
        for cfg in lines:
            unplanned_dt = max(
                0.2,
                rng.normal(cfg["base_unplanned_dt"], 0.38)
                - (0.55 * pilot_factor if "Line B" in cfg["line"] else 0.0),
            )
            changeover_dt = max(
                0.25,
                rng.normal(cfg["base_changeover_dt"], 0.25)
                - (0.40 * pilot_factor if "Line B" in cfg["line"] else 0.0),
            )
            total_dt = min(cfg["planned_hrs"] - 2.0, unplanned_dt + changeover_dt)
            operating_hrs = cfg["planned_hrs"] - total_dt
            availability = operating_hrs / cfg["planned_hrs"]

            perf_eff = float(np.clip(rng.normal(cfg["base_perf"], 0.025), 0.72, 0.99))
            ideal_units = operating_hrs * cfg["ideal_rate"]
            total_units = int(round(ideal_units * perf_eff))
            planned_units = int(round((cfg["planned_hrs"] - 1.0) * cfg["ideal_rate"] * 0.92))

            scrap_rate = float(
                np.clip(
                    rng.normal(cfg["base_scrap"], 0.008)
                    - (0.015 * pilot_factor if "Line B" in cfg["line"] else 0.0),
                    0.005,
                    0.12,
                )
            )
            scrap_units = int(round(total_units * scrap_rate))
            good_units = max(0, total_units - scrap_units)
            quality = good_units / total_units if total_units > 0 else 1.0
            oee = availability * perf_eff * quality

            labor_hrs = cfg["planned_hrs"] * cfg["operators"]
            labor_productivity = good_units / labor_hrs
            scrap_cost = scrap_units * cfg["unit_cost"]
            downtime_cost = total_dt * (cfg["ideal_rate"] * cfg["unit_cost"] * 0.35)
            inefficiency_cost = scrap_cost + downtime_cost

            records.append(
                {
                    "date": pd.Timestamp(d),
                    "facility": cfg["facility"],
                    "line": cfg["line"],
                    "product_family": cfg["product_family"],
                    "planned_hrs": cfg["planned_hrs"],
                    "operating_hrs": round(operating_hrs, 2),
                    "unplanned_downtime_hrs": round(unplanned_dt, 2),
                    "changeover_hrs": round(changeover_dt, 2),
                    "total_downtime_hrs": round(total_dt, 2),
                    "planned_units": planned_units,
                    "total_units": total_units,
                    "good_units": good_units,
                    "scrap_units": scrap_units,
                    "availability": round(availability * 100, 2),
                    "performance": round(perf_eff * 100, 2),
                    "quality": round(quality * 100, 2),
                    "oee": round(oee * 100, 2),
                    "fpy": round((quality - 0.006) * 100, 2),
                    "labor_hrs": labor_hrs,
                    "labor_productivity": round(labor_productivity, 2),
                    "scrap_cost": round(scrap_cost, 2),
                    "downtime_cost": round(downtime_cost, 2),
                    "inefficiency_cost": round(inefficiency_cost, 2),
                    "unit_cost": cfg["unit_cost"],
                }
            )
    return pd.DataFrame(records)


def get_downtime_and_defect_logs() -> pd.DataFrame:
    """Illustrative Pareto breakdown of downtime and scrap events."""
    rows = [
        {"category": "Downtime", "cause": "Die & Fixture Changeover Delays", "line": "Line B — Automated Stamping & Press", "hours_or_units": 148.5, "cost_impact": 84200, "count": 92},
        {"category": "Downtime", "cause": "Pneumatic Feeder Jam / Sensor Fault", "line": "Line B — Automated Stamping & Press", "hours_or_units": 112.0, "cost_impact": 63800, "count": 74},
        {"category": "Downtime", "cause": "Spindle Tool Wear & Unplanned Offset", "line": "Line A — CNC Machining Cell", "hours_or_units": 78.4, "cost_impact": 51400, "count": 48},
        {"category": "Downtime", "cause": "Material Staging / Coil Replenishment Wait", "line": "Line B — Automated Stamping & Press", "hours_or_units": 54.0, "cost_impact": 30800, "count": 61},
        {"category": "Downtime", "cause": "Robotic Weld Tip Dress & Calibration", "line": "Line C — Robotic Weld & Final Assembly", "hours_or_units": 41.2, "cost_impact": 28900, "count": 39},
        {"category": "Downtime", "cause": "PLC Communication Timeout", "line": "Line A — CNC Machining Cell", "hours_or_units": 26.5, "cost_impact": 17300, "count": 19},
        {"category": "Defects", "cause": "Dimensional Burr / Edge Deformation", "line": "Line B — Automated Stamping & Press", "hours_or_units": 3840, "cost_impact": 72000, "count": 115},
        {"category": "Defects", "cause": "Bore Tolerance Out-of-Spec", "line": "Line A — CNC Machining Cell", "hours_or_units": 1420, "cost_impact": 60350, "count": 53},
        {"category": "Defects", "cause": "Surface Scratch During Transfer", "line": "Line B — Automated Stamping & Press", "hours_or_units": 1950, "cost_impact": 36560, "count": 68},
        {"category": "Defects", "cause": "Weld Porosity / Incomplete Fusion", "line": "Line C — Robotic Weld & Final Assembly", "hours_or_units": 610, "cost_impact": 41480, "count": 29},
        {"category": "Defects", "cause": "Missing Fastener / Torque Deviation", "line": "Line C — Robotic Weld & Final Assembly", "hours_or_units": 390, "cost_impact": 26520, "count": 22},
    ]
    return pd.DataFrame(rows)


INITIAL_PROJECTS = [
    {
        "project_id": "CI-2026-01",
        "name": "Line B Stamping OEE & SMED Changeover Optimization",
        "line": "Line B — Automated Stamping & Press",
        "sponsor": "E. Vance (VP Operations)",
        "owner": "J. Miller (CI Lead / Black Belt)",
        "dmaic_stage": "Improve",
        "pm_phase": "Executing",
        "status": "On Track",
        "start_date": "2026-09-01",
        "target_date": "2026-12-18",
        "planned_budget": 48000.0,
        "actual_spend": 31500.0,
        "forecast_spend": 46200.0,
        "annualized_savings_forecast": 195000.0,
        "annualized_savings_pilot": 142000.0,
        "annualized_savings_realized": 68000.0,
        "problem_statement": "Line B averages 64.8% OEE (vs. 78.0% target) due to 99-minute average die changeovers and recurring pneumatic feeder micro-stops, causing 14% missed schedule attainment.",
        "business_case": "Recovering 1.2 operating hours/day and cutting scrap from 5.4% to 2.8% unlocks 38,000+ good brackets/year without capital press expansion.",
        "objective": "Increase Line B OEE from 64.8% to >= 76.0%, cut mean changeover time by 45%, and lower scrap below 3.0% by Dec 18, 2026.",
        "scope": "In Scope: Press 201-204 die staging, SMED externalization, optical feeder sensors. Out of Scope:ERP master scheduling & upstream steel mill slitting.",
        "deliverables": "1. Standardized SMED changeover cart & visual checklist; 2. Quick-release hydraulic die clamps; 3. Optical feed-strip alignment sensor; 4. Updated Operator SOP & Control Plan.",
        "success_criteria": "30-day sustained OEE >= 75%, changeover <= 52 min, CpK >= 1.33 on bracket flange width.",
        "constraints": "All mechanical retrofits must occur during scheduled weekend maintenance windows.",
        "assumptions": "Toolroom machinists available 20 hrs/week; supplier lead time for clamps <= 3 weeks.",
        "ctq_requirements": "Flange width 24.0 +/- 0.15 mm; Changeover <= 52 min; Zero safety interlock bypasses.",
        "baseline_metric": "OEE: 64.8% | Changeover: 99 min | Scrap: 5.4%",
        "target_metric": "OEE: 76.0% | Changeover: 52 min | Scrap: 2.8%",
        "data_collection_plan": "Automated PLC cycle logger + operator downtime reason tablet across 2 shifts for 30 production days (n=60 shifts).",
        "root_causes": "1. Internal die pre-heating & bolt torqueing performed while press is stopped (62% of changeover); 2. Worn feeder guide rails causing strip skew.",
        "countermeasures": "1. Externalize die pre-staging onto rolling carts (SMED); 2. Install hardened self-centering guide rails + optical edge sensor.",
        "pilot_results": "2-week pilot on Shift 1 reduced changeover from 99 min to 56 min (-43%) and cut feeder jams by 68%.",
        "control_plan": "Daily shift changeover timer audit; SPC X-bar/R chart on flange width every 250 strokes; PM check on feeder guides every 50,000 cycles.",
        "kpi_owner": "M. Torres (Press Room Area Supervisor)",
        "monitoring_freq": "Per Shift (Changeover) / Every 2 Hours (SPC)",
        "operating_ranges": "Changeover: 45-55 min | OEE: >= 75% | Scrap: <= 3.0%",
        "escalation_triggers": "2 consecutive changeovers > 60 min or 3 consecutive scrap bins > 3.5% triggers Tier-2 Engineering containment.",
        "sop_ref": "SOP-PR-204-RevC (SMED Die Change & Feeder Setup)",
    },
    {
        "project_id": "CI-2026-02",
        "name": "Line A CNC Tool Wear & Bore Scrap Reduction",
        "line": "Line A — CNC Machining Cell",
        "sponsor": "D. Kowalski (Plant Manager)",
        "owner": "S. Patel (Manufacturing Engineer)",
        "dmaic_stage": "Analyze",
        "pm_phase": "Planning",
        "status": "At Risk",
        "start_date": "2026-10-05",
        "target_date": "2027-01-30",
        "planned_budget": 32000.0,
        "actual_spend": 11200.0,
        "forecast_spend": 34500.0,
        "annualized_savings_forecast": 118000.0,
        "annualized_savings_pilot": 0.0,
        "annualized_savings_realized": 0.0,
        "problem_statement": "Line A housing bore out-of-spec defects average 3.2% ($60.3k/qtr), spiking after 180 cycles per insert.",
        "business_case": "Reducing bore scrap by 60% eliminates rework sorting and saves $118k/yr in scrapped aluminum castings.",
        "objective": "Reduce Line A bore scrap rate from 3.2% to <= 1.2% and extend insert tool life stability.",
        "scope": "In Scope: CNC Cells 1-3 finish boring pass & coolant concentration monitoring. Out of Scope: Raw casting foundry tooling.",
        "deliverables": "Predictive tool-offset compensation table; automated refractometer coolant check; revised tool change interval.",
        "success_criteria": "Bore scrap <= 1.2% over 4 consecutive weeks; zero customer escapes.",
        "constraints": "No disruption to Tier-1 automotive customer delivery schedule.",
        "assumptions": "Spindle thermal drift curve is repeatable across shifts.",
        "ctq_requirements": "Main bore ID 52.00 +/- 0.02 mm; Surface roughness Ra <= 1.6 um.",
        "baseline_metric": "Scrap: 3.2% | OEE: 74.1% | Unplanned DT: 1.45 hrs/day",
        "target_metric": "Scrap: 1.2% | OEE: 79.0% | Unplanned DT: 0.90 hrs/day",
        "data_collection_plan": "CMM coordinate measurement sample (5 pcs/hr) correlated with spindle load & cycle count.",
        "root_causes": "Thermal expansion during morning startup + fixed 250-part tool change interval exceeding insert wear threshold.",
        "countermeasures": "Implement warm-up macro cycle and reduce insert index threshold to 175 parts with auto-wear offset.",
        "pilot_results": "Pending Gage R&R sign-off before Shift 2 trial.",
        "control_plan": "First-piece CMM verification post-warm-up; PLC cycle counter hard-stop at 175 parts.",
        "kpi_owner": "R. Chen (Quality Engineering Lead)",
        "monitoring_freq": "Hourly CMM / Automated PLC Counter",
        "operating_ranges": "Bore ID: 51.985 - 52.015 mm | Coolant Brix: 7.5% - 9.0%",
        "escalation_triggers": "Any CMM reading within 10% of spec limit triggers immediate tool offset adjustment.",
        "sop_ref": "SOP-MC-108-RevA (Finish Boring Thermal & Tool Control)",
    },
    {
        "project_id": "CI-2026-03",
        "name": "Line C Robotic Weld Cell Cycle & Tip Dress Standardization",
        "line": "Line C — Robotic Weld & Final Assembly",
        "sponsor": "E. Vance (VP Operations)",
        "owner": "J. Miller (CI Lead / Black Belt)",
        "dmaic_stage": "Control",
        "pm_phase": "Closing",
        "status": "Completed",
        "start_date": "2026-06-15",
        "target_date": "2026-10-15",
        "planned_budget": 24000.0,
        "actual_spend": 22400.0,
        "forecast_spend": 22400.0,
        "annualized_savings_forecast": 96000.0,
        "annualized_savings_pilot": 102000.0,
        "annualized_savings_realized": 104500.0,
        "problem_statement": "Inconsistent manual weld tip dressing caused 41 hrs/qtr downtime and 2.1% weld porosity defects.",
        "business_case": "Automated scheduled tip dressing stabilizes weld current and recovers 3.5% net line capacity.",
        "objective": "Reduce weld porosity scrap from 2.1% to <= 0.8% and standardize tip dress cycle time.",
        "scope": "In Scope: Weld Stations W1-W4. Out of Scope: Final packaging conveyor.",
        "deliverables": "Auto tip-dresser mount; PLC weld current threshold alarm; visual standard work sheet.",
        "success_criteria": "Porosity <= 0.8% for 60 days; ROI > 250%.",
        "constraints": "Completed within Q3 capital maintenance budget.",
        "assumptions": "Standard copper-chromium cap geometry maintained.",
        "ctq_requirements": "Weld nugget diameter >= 5.5 mm; Zero burn-through.",
        "baseline_metric": "Porosity Scrap: 2.1% | OEE: 81.2%",
        "target_metric": "Porosity Scrap: 0.8% | OEE: 84.5%",
        "data_collection_plan": "Ultrasonic weld inspection logs + robot controller fault history.",
        "root_causes": "Operators delayed tip dressing until visual weld spatter appeared.",
        "countermeasures": "Programmed automatic 12-second tip dress every 120 spot welds during part transfer.",
        "pilot_results": "Porosity dropped to 0.65% over 4-week validation; zero unplanned tip faults.",
        "control_plan": "Weekly ultrasonic destructive peel audit + automated robot current envelope interlock.",
        "kpi_owner": "L. Gomez (Assembly Area Manager)",
        "monitoring_freq": "Continuous PLC / Weekly Peel Audit",
        "operating_ranges": "Weld Current: 9.8 - 10.6 kA | Tip Dress Interval: 120 welds",
        "escalation_triggers": "2 consecutive current envelope warnings pause robot cell for cap replacement.",
        "sop_ref": "SOP-WD-302-RevD (Robotic Spot Weld Maintenance)",
    },
]

INITIAL_TASKS = [
    {"task_id": "TSK-101", "project_id": "CI-2026-01", "title": "Time-study 10 baseline die changeovers (internal vs external)", "description": "Video & stopwatch breakdown of Press 201-204 changeover elements.", "owner": "J. Miller", "priority": "High", "status": "Done", "sprint": "Sprint 3 (Current)", "due_date": "2026-10-12", "effort_hrs": 16, "category": "Measure"},
    {"task_id": "TSK-102", "project_id": "CI-2026-01", "title": "Fabricate 2 rolling die pre-staging carts", "description": "In-house maintenance weld shop build with alignment pins.", "owner": "K. Brooks", "priority": "High", "status": "Done", "sprint": "Sprint 3 (Current)", "due_date": "2026-11-05", "effort_hrs": 24, "category": "Improve"},
    {"task_id": "TSK-103", "project_id": "CI-2026-01", "title": "Install optical strip-edge sensor on Press 202 feeder", "description": "Wire sensor into PLC interlock to halt before misfeed jam.", "owner": "A. Nguyen", "priority": "High", "status": "Review", "sprint": "Sprint 3 (Current)", "due_date": "2026-12-03", "effort_hrs": 14, "category": "Improve"},
    {"task_id": "TSK-104", "project_id": "CI-2026-01", "title": "Train Shift 1 & Shift 2 operators on SMED checklist", "description": "Hands-on pit-stop simulation and sign-off.", "owner": "M. Torres", "priority": "Medium", "status": "In Progress", "sprint": "Sprint 3 (Current)", "due_date": "2026-12-08", "effort_hrs": 12, "category": "Control"},
    {"task_id": "TSK-105", "project_id": "CI-2026-02", "title": "Complete 30-part Gage R&R on Bore CMM fixture", "description": "Verify measurement system %GRR < 10% before capability study.", "owner": "R. Chen", "priority": "High", "status": "In Progress", "sprint": "Sprint 3 (Current)", "due_date": "2026-12-05", "effort_hrs": 10, "category": "Measure"},
    {"task_id": "TSK-106", "project_id": "CI-2026-02", "title": "Log spindle thermal drift curve over first 90 mins", "description": "Measure bore ID every 10 parts from cold start.", "owner": "S. Patel", "priority": "Medium", "status": "To Do", "sprint": "Sprint 3 (Current)", "due_date": "2026-12-10", "effort_hrs": 8, "category": "Analyze"},
    {"task_id": "TSK-107", "project_id": "CI-2026-01", "title": "Publish Control Plan & Tier-2 escalation board", "description": "Integrate SPC triggers into daily morning Gemba walk.", "owner": "J. Miller", "priority": "Medium", "status": "To Do", "sprint": "Sprint 4 (Next)", "due_date": "2026-12-16", "effort_hrs": 6, "category": "Control"},
    {"task_id": "TSK-108", "project_id": "CI-2026-02", "title": "Draft CNC warm-up macro G-code update", "description": "Test 6-minute spindle warm-up routine in simulation.", "owner": "S. Patel", "priority": "Low", "status": "Backlog", "sprint": "Sprint 4 (Next)", "due_date": "2026-12-22", "effort_hrs": 12, "category": "Improve"},
]

INITIAL_RISKS = [
    {"risk_id": "RSK-01", "project_id": "CI-2026-01", "description": "Hydraulic clamp delivery delayed by customs clearance", "probability": 3, "impact": 4, "mitigation": "Pre-qualified domestic backup distributor; staged manual cam clamps for pilot.", "owner": "J. Miller", "status": "Mitigated"},
    {"risk_id": "RSK-02", "project_id": "CI-2026-01", "description": "Second-shift operators revert to legacy internal changeover sequence", "probability": 3, "impact": 4, "mitigation": "Shadow board tool kitting + shift lead sign-off on first 15 changeovers.", "owner": "M. Torres", "status": "Open"},
    {"risk_id": "RSK-03", "project_id": "CI-2026-02", "description": "Reducing insert life to 175 parts increases consumable tooling budget by $4k/yr", "probability": 4, "impact": 2, "mitigation": "Negotiated bulk insert pricing; net savings still > $110k/yr.", "owner": "S. Patel", "status": "Accepted"},
    {"risk_id": "RSK-04", "project_id": "CI-2026-02", "description": "Limited CMM availability during peak end-of-month shipments", "probability": 4, "impact": 3, "mitigation": "Reserved dedicated 30-min quality lab slot at 07:30 and 15:30.", "owner": "R. Chen", "status": "Open"},
]

INITIAL_STAKEHOLDERS = [
    {"stakeholder_id": "STK-01", "project_id": "CI-2026-01", "name": "Elena Vance", "role": "VP of Operations (Sponsor)", "responsibility": "Capital sign-off & cross-department priority", "influence": "High", "interest": "High", "communication": "Bi-weekly Executive Steering Brief"},
    {"stakeholder_id": "STK-02", "project_id": "CI-2026-01", "name": "Marco Torres", "role": "Press Room Supervisor", "responsibility": "Shift scheduling, operator coaching, daily Gemba audit", "influence": "High", "interest": "High", "communication": "Daily Tier-1 Standup (15 min)"},
    {"stakeholder_id": "STK-03", "project_id": "CI-2026-01", "name": "Kevin Brooks", "role": "Maintenance & Tooling Lead", "responsibility": "Cart fabrication, sensor wiring, PM schedule", "influence": "Medium", "interest": "High", "communication": "Twice-weekly Engineering Sync"},
    {"stakeholder_id": "STK-04", "project_id": "CI-2026-02", "name": "David Kowalski", "role": "Plant 1 Manager", "responsibility": "Resource allocation & customer delivery protection", "influence": "High", "interest": "Medium", "communication": "Weekly Operational Review"},
]

INITIAL_SCHEDULE = [
    {"milestone_id": "MS-01", "project_id": "CI-2026-01", "task": "Define & Charter Sign-Off", "owner": "J. Miller", "start": "2026-09-01", "end": "2026-09-14", "dependency": "None", "progress": 100, "status": "Completed"},
    {"milestone_id": "MS-02", "project_id": "CI-2026-01", "task": "Baseline Time Study & Capability Measurement", "owner": "J. Miller", "start": "2026-09-15", "end": "2026-10-05", "dependency": "MS-01", "progress": 100, "status": "Completed"},
    {"milestone_id": "MS-03", "project_id": "CI-2026-01", "task": "Root Cause & SMED Element Classification", "owner": "S. Patel", "start": "2026-10-06", "end": "2026-10-24", "dependency": "MS-02", "progress": 100, "status": "Completed"},
    {"milestone_id": "MS-04", "project_id": "CI-2026-01", "task": "Cart Fabrication & Optical Sensor Retrofit", "owner": "K. Brooks", "start": "2026-10-25", "end": "2026-11-22", "dependency": "MS-03", "progress": 90, "status": "In Progress"},
    {"milestone_id": "MS-05", "project_id": "CI-2026-01", "task": "Multi-Shift Pilot & Operator Certification", "owner": "M. Torres", "start": "2026-11-23", "end": "2026-12-09", "dependency": "MS-04", "progress": 65, "status": "In Progress"},
    {"milestone_id": "MS-06", "project_id": "CI-2026-01", "task": "Control Plan Handover & Financial Sign-Off", "owner": "J. Miller", "start": "2026-12-10", "end": "2026-12-18", "dependency": "MS-05", "progress": 15, "status": "Scheduled"},
]
