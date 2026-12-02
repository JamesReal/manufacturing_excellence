"""
Module 4: Agile Project Board
Interactive Kanban delivery board, sprint planning, WIP limits, and sprint burndown visualization.
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from utils.database import insert_row, update_task_status, delete_task
from utils.charts import apply_clean_layout
from utils.methodology_guide import render_beginner_banner

KANBAN_COLS = ["Backlog", "To Do", "In Progress", "Review", "Done"]


def render_agile_board(tasks_df: pd.DataFrame, projects_df: pd.DataFrame):
    st.markdown('<div class="section-header">Agile Delivery & Kanban Execution Board</div>', unsafe_allow_html=True)
    render_beginner_banner(
        title="4. Agile & Kanban Execution Board",
        what_it_is="A visual 'to-do' board (Kanban = Japanese for 'signboard') divided into 5 columns from Backlog to Done, paired with a Sprint Burndown chart tracking remaining work hours over a 10-day sprint.",
        why_it_matters="When engineers start 10 tasks at once, nothing gets finished. Setting a WIP (Work-In-Progress) Limit forces the team to finish active tasks before starting new ones, speeding up delivery.",
        key_terms="Kanban (visual workflow board tracking tasks across columns) • Sprint (a focused 1- to 2-week work cycle with a clear goal) • WIP Limit (Work-In-Progress cap preventing multitasking bottlenecks) • Burndown Chart (tracks remaining work hours day-by-day against the ideal finish line) • SMED (Single-Minute Exchange of Die: fast pit-stop machine setups) • Gage R&R (Repeatability & Reproducibility gauge test)"
    )

    f1, f2, f3 = st.columns([1.3, 1.3, 1.0])
    sprints = ["All Sprints"] + sorted(tasks_df["sprint"].unique().tolist())
    sel_sprint = f1.selectbox("Sprint Filter", sprints, index=1 if "Sprint 3 (Current)" in sprints else 0)

    proj_opts = ["All Projects"] + [f"{r['project_id']} — {r['name']}" for _, r in projects_df.iterrows()]
    sel_proj = f2.selectbox("Associated Project", proj_opts)

    wip_limit = f3.number_input("In-Progress WIP Limit", min_value=1, max_value=10, value=3)

    filtered = tasks_df.copy()
    if sel_sprint != "All Sprints":
        filtered = filtered[filtered["sprint"] == sel_sprint]
    if sel_proj != "All Projects":
        pid = sel_proj.split(" — ")[0]
        filtered = filtered[filtered["project_id"] == pid]

    # Sprint metrics strip
    total_tasks = len(filtered)
    done_tasks = int((filtered["status"] == "Done").sum())
    in_prog = int((filtered["status"] == "In Progress").sum())
    total_hrs = filtered["effort_hrs"].sum()
    done_hrs = filtered[filtered["status"] == "Done"]["effort_hrs"].sum()
    comp_pct = (done_hrs / total_hrs * 100) if total_hrs > 0 else 0.0

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Sprint Goal", "Complete Line B SMED Sensor & Gage R&R")
    m2.metric("Tasks Completed", f"{done_tasks} / {total_tasks}", f"{comp_pct:.0f}% effort burned")
    m3.metric("Active WIP (In Progress)", f"{in_prog} / {wip_limit}", delta="Within WIP Limit" if in_prog <= wip_limit else "WIP Limit Exceeded", delta_color="normal" if in_prog <= wip_limit else "inverse")
    m4.metric("Remaining Effort", f"{max(0.0, total_hrs - done_hrs):.0f} hrs")

    # Add Task Expander
    with st.expander("+ Create Kanban Task / Backlog Item"):
        with st.form("new_kanban_task"):
            c1, c2, c3 = st.columns([2, 1, 1])
            t_title = c1.text_input("Task Title")
            t_proj = c2.selectbox("Project ID", projects_df["project_id"].tolist())
            t_owner = c3.text_input("Owner", value="J. Miller")
            t_desc = st.text_area("Acceptance Criteria / Description", height=65)
            c4, c5, c6, c7, c8 = st.columns(5)
            t_prio = c4.selectbox("Priority", ["High", "Medium", "Low"])
            t_stat = c5.selectbox("Initial Column", KANBAN_COLS, index=1)
            t_sprint = c6.selectbox("Sprint", ["Sprint 3 (Current)", "Sprint 4 (Next)", "Product Backlog"])
            t_due = c7.text_input("Due Date", value="2026-12-12")
            t_hrs = c8.number_input("Est. Effort (hrs)", min_value=1.0, max_value=80.0, value=8.0)
            t_cat = st.selectbox("DMAIC / Lean Category", ["Define", "Measure", "Analyze", "Improve", "Control", "Kaizen"])
            if st.form_submit_button("Add to Board") and t_title.strip():
                insert_row("tasks", {
                    "task_id": f"TSK-{101 + len(tasks_df) + 10}",
                    "project_id": t_proj,
                    "title": t_title.strip(),
                    "description": t_desc,
                    "owner": t_owner,
                    "priority": t_prio,
                    "status": t_stat,
                    "sprint": t_sprint,
                    "due_date": t_due,
                    "effort_hrs": t_hrs,
                    "category": t_cat,
                })
                st.success("Task added to board.")
                st.rerun()

    # Interactive 5-Column Kanban Board
    cols = st.columns(5)
    for idx, col_name in enumerate(KANBAN_COLS):
        col_tasks = filtered[filtered["status"] == col_name]
        warn_badge = " (WIP!)" if (col_name == "In Progress" and len(col_tasks) > wip_limit) else ""
        cols[idx].markdown(f"**{col_name} ({len(col_tasks)}){warn_badge}**")
        for _, task in col_tasks.iterrows():
            prio_cls = task["priority"].lower()
            with cols[idx].container(border=True):
                st.markdown(f"**{task['title']}**")
                st.caption(f"{task['project_id']} • {task['category']} • {task['effort_hrs']:.0f}h")
                st.markdown(
                    f"**[{task['priority']}]** "
                    f"<span style='font-size:0.76rem; color:#475569;'>{task['owner']} • Due {task['due_date']}</span>",
                    unsafe_allow_html=True,
                )
                if task["description"]:
                    st.caption(task["description"])

                b_prev, b_next, b_del = st.columns([1, 1, 0.7])
                if idx > 0:
                    if b_prev.button("◀", key=f"prev_{task['task_id']}", help=f"Move to {KANBAN_COLS[idx-1]}"):
                        update_task_status(task["task_id"], KANBAN_COLS[idx - 1])
                        st.rerun()
                if idx < len(KANBAN_COLS) - 1:
                    if b_next.button("▶", key=f"next_{task['task_id']}", help=f"Move to {KANBAN_COLS[idx+1]}"):
                        update_task_status(task["task_id"], KANBAN_COLS[idx + 1])
                        st.rerun()
                if b_del.button("✕", key=f"del_{task['task_id']}", help="Delete task"):
                    delete_task(task["task_id"])
                    st.rerun()

    # Sprint Burndown Chart
    st.markdown('<div class="section-header">Sprint Effort Burndown (Illustrative Sprint 3 Trajectory)</div>', unsafe_allow_html=True)
    days = [f"Day {i}" for i in range(1, 11)]
    ideal_burn = [round(total_hrs * (1 - i / 9), 1) for i in range(10)]
    actual_burn = [round(total_hrs * f, 1) if f is not None else None for f in [1.0, 0.94, 0.88, 0.76, 0.68, 0.55, 0.45, max(0.0, 1 - comp_pct / 100.0), None, None]]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=days, y=ideal_burn, name="Ideal Remaining Effort (hrs)", line=dict(color="#94A3B8", dash="dash")))
    fig.add_trace(go.Scatter(x=days, y=actual_burn, name="Actual Remaining Effort (hrs)", mode="lines+markers", line=dict(color="#1D4ED8", width=2.5)))
    fig.update_yaxes(title="Remaining Effort (Hours)")
    st.plotly_chart(apply_clean_layout(fig, "Sprint Burndown Chart", height=300), use_container_width=True, theme=None)
