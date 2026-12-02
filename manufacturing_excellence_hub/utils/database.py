"""
SQLite persistence layer for Manufacturing Excellence Hub.
Handles projects, tasks (Kanban), risks, stakeholders, schedule milestones, and root cause logs.
"""
import sqlite3
import pandas as pd
from pathlib import Path
from data.synthetic_data import (
    INITIAL_PROJECTS,
    INITIAL_TASKS,
    INITIAL_RISKS,
    INITIAL_STAKEHOLDERS,
    INITIAL_SCHEDULE,
)

DB_PATH = Path("manufacturing_excellence.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(force_reset: bool = False):
    conn = get_connection()
    cur = conn.cursor()

    if force_reset:
        for tbl in ["projects", "tasks", "risks", "stakeholders", "schedule", "rca_logs"]:
            cur.execute(f"DROP TABLE IF EXISTS {tbl}")

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS projects (
            project_id TEXT PRIMARY KEY,
            name TEXT,
            line TEXT,
            sponsor TEXT,
            owner TEXT,
            dmaic_stage TEXT,
            pm_phase TEXT,
            status TEXT,
            start_date TEXT,
            target_date TEXT,
            planned_budget REAL,
            actual_spend REAL,
            forecast_spend REAL,
            annualized_savings_forecast REAL,
            annualized_savings_pilot REAL,
            annualized_savings_realized REAL,
            problem_statement TEXT,
            business_case TEXT,
            objective TEXT,
            scope TEXT,
            deliverables TEXT,
            success_criteria TEXT,
            constraints TEXT,
            assumptions TEXT,
            ctq_requirements TEXT,
            baseline_metric TEXT,
            target_metric TEXT,
            data_collection_plan TEXT,
            root_causes TEXT,
            countermeasures TEXT,
            pilot_results TEXT,
            control_plan TEXT,
            kpi_owner TEXT,
            monitoring_freq TEXT,
            operating_ranges TEXT,
            escalation_triggers TEXT,
            sop_ref TEXT
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            task_id TEXT PRIMARY KEY,
            project_id TEXT,
            title TEXT,
            description TEXT,
            owner TEXT,
            priority TEXT,
            status TEXT,
            sprint TEXT,
            due_date TEXT,
            effort_hrs REAL,
            category TEXT
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS risks (
            risk_id TEXT PRIMARY KEY,
            project_id TEXT,
            description TEXT,
            probability INTEGER,
            impact INTEGER,
            mitigation TEXT,
            owner TEXT,
            status TEXT
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS stakeholders (
            stakeholder_id TEXT PRIMARY KEY,
            project_id TEXT,
            name TEXT,
            role TEXT,
            responsibility TEXT,
            influence TEXT,
            interest TEXT,
            communication TEXT
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS schedule (
            milestone_id TEXT PRIMARY KEY,
            project_id TEXT,
            task TEXT,
            owner TEXT,
            start TEXT,
            end TEXT,
            dependency TEXT,
            progress INTEGER,
            status TEXT
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS rca_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id TEXT,
            tool_type TEXT,
            title TEXT,
            summary TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    # Seed if empty
    cur.execute("SELECT COUNT(*) FROM projects")
    if cur.fetchone()[0] == 0:
        for p in INITIAL_PROJECTS:
            cols = ", ".join(p.keys())
            placeholders = ", ".join(["?"] * len(p))
            cur.execute(f"INSERT INTO projects ({cols}) VALUES ({placeholders})", list(p.values()))

    cur.execute("SELECT COUNT(*) FROM tasks")
    if cur.fetchone()[0] == 0:
        for t in INITIAL_TASKS:
            cols = ", ".join(t.keys())
            placeholders = ", ".join(["?"] * len(t))
            cur.execute(f"INSERT INTO tasks ({cols}) VALUES ({placeholders})", list(t.values()))

    cur.execute("SELECT COUNT(*) FROM risks")
    if cur.fetchone()[0] == 0:
        for r in INITIAL_RISKS:
            cols = ", ".join(r.keys())
            placeholders = ", ".join(["?"] * len(r))
            cur.execute(f"INSERT INTO risks ({cols}) VALUES ({placeholders})", list(r.values()))

    cur.execute("SELECT COUNT(*) FROM stakeholders")
    if cur.fetchone()[0] == 0:
        for s in INITIAL_STAKEHOLDERS:
            cols = ", ".join(s.keys())
            placeholders = ", ".join(["?"] * len(s))
            cur.execute(f"INSERT INTO stakeholders ({cols}) VALUES ({placeholders})", list(s.values()))

    cur.execute("SELECT COUNT(*) FROM schedule")
    if cur.fetchone()[0] == 0:
        for m in INITIAL_SCHEDULE:
            cols = ", ".join(m.keys())
            placeholders = ", ".join(["?"] * len(m))
            cur.execute(f"INSERT INTO schedule ({cols}) VALUES ({placeholders})", list(m.values()))

    conn.commit()
    conn.close()


def fetch_df(table: str) -> pd.DataFrame:
    conn = get_connection()
    df = pd.read_sql_query(f"SELECT * FROM {table}", conn)
    conn.close()
    return df


def upsert_project(data: dict):
    conn = get_connection()
    cur = conn.cursor()
    cols = ", ".join(data.keys())
    placeholders = ", ".join(["?"] * len(data))
    updates = ", ".join([f"{k}=excluded.{k}" for k in data.keys() if k != "project_id"])
    sql = f"""
        INSERT INTO projects ({cols}) VALUES ({placeholders})
        ON CONFLICT(project_id) DO UPDATE SET {updates}
    """
    cur.execute(sql, list(data.values()))
    conn.commit()
    conn.close()


def insert_row(table: str, data: dict):
    conn = get_connection()
    cur = conn.cursor()
    cols = ", ".join(data.keys())
    placeholders = ", ".join(["?"] * len(data))
    cur.execute(f"INSERT OR REPLACE INTO {table} ({cols}) VALUES ({placeholders})", list(data.values()))
    conn.commit()
    conn.close()


def update_task_status(task_id: str, new_status: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE tasks SET status = ? WHERE task_id = ?", (new_status, task_id))
    conn.commit()
    conn.close()


def delete_task(task_id: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM tasks WHERE task_id = ?", (task_id,))
    conn.commit()
    conn.close()
